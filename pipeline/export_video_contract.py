"""Export a private, portable edit package from the T06 library and a T13 script.

No acquisition, generation, network, or modification of the source episode.
Only files with explicit, revision-bound local-edit decisions are copied.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import tempfile
from pathlib import Path

from pipeline.editing_library import build_library, requires_evidence
from pipeline.video_contract_v1 import validate as contract

SCHEMA_HASH = "46d71eb6ab8ea5832acbafb7f922d4e4bd7c05da1ffae248e58fef1a5b06c202"
VALIDATOR_HASH = "ab40806697ac9ff0feaa94199e8e0649c1e9f2b202d3d00adb121d44c3338422"


def pin():
    for file, digest in (("schema.json", SCHEMA_HASH), ("validate.py", VALIDATOR_HASH)):
        if contract.file_hash(contract.HERE / file) != digest:
            raise ValueError(f"T13 pinned {file} changed")


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def decisions(path, script, digest):
    if path is None:
        return {}, {}
    doc, _ = contract.read_json(path)
    if not isinstance(doc, dict) or set(doc) != {"script_sha256","episode_id","revision","bindings","decisions"}:
        raise ValueError("invalid decision document")
    if (doc["script_sha256"], doc["episode_id"], doc["revision"]) != (digest, script["episode_id"], script["revision"]):
        raise ValueError("stale decision document")
    if type(doc["revision"]) is not int:
        raise ValueError("invalid decision revision")
    if not isinstance(doc["bindings"], list) or not isinstance(doc["decisions"], list):
        raise ValueError("bindings and decisions must be arrays")
    bindings, reviews = {}, {}
    for row in doc["bindings"]:
        if (not isinstance(row, dict) or set(row) != {"cue_id", "library_cue_id"}
                or any(not isinstance(x, str) or not x for x in row.values())):
            raise ValueError("invalid binding")
        if row["cue_id"] in bindings or row["library_cue_id"] in bindings.values():
            raise ValueError("duplicate binding")
        bindings[row["cue_id"]] = row["library_cue_id"]
    fields = {"cue_id","sha256","permission","audio_use","source","license","creator","documentary_confirmed","review_ref"}
    for row in doc["decisions"]:
        if not isinstance(row, dict) or set(row) != fields:
            raise ValueError("invalid local edit decision")
        if (any(not isinstance(row[k], str) for k in fields - {"documentary_confirmed"})
                or type(row["documentary_confirmed"]) is not bool or not row["review_ref"].strip()
                or row["permission"] not in contract.PERMITTED | {"uncertain","denied"}
                or row["audio_use"] not in {"mute","authorized","not_applicable"}):
            raise ValueError("invalid local edit decision values")
        if row["cue_id"] in reviews:
            raise ValueError("duplicate decision")
        reviews[row["cue_id"]] = row
    return bindings, reviews


def review_reasons(source, cue, scene, claims, review):
    problems = list(source["problems"])
    if source["status"] != "READY_FOR_LOCAL_EDIT":
        problems.append("library_not_ready")
    if (cue["role"] in ("evidence","chart")) != requires_evidence(source):
        problems.append("library_role_mismatch")
    expected_evidence = {claims[r["id"]]["evidence_id"] for r in cue["claims"]}
    if cue["role"] in ("evidence", "chart") and set(source["evidence_ids"]) != expected_evidence:
        problems.append("evidence_binding_mismatch")
    a,b = scene["times"]["estimated"]
    left = a + cue.get("offset_s", 0)
    right = left + cue.get("duration_s", b-a)
    if not (math.isclose(left, source["start_seconds"], abs_tol=1e-6, rel_tol=0) and
            math.isclose(right, source["end_seconds"], abs_tol=1e-6, rel_tol=0)):
        problems.append("estimated_interval_mismatch")
    if not review:
        problems.append("local_edit_decision_missing")
        return problems
    if any(review[k] != v for k,v in {
        "sha256":source["details"].get("sha256"),"source":source["source_url"],
        "license":source["license"],"creator":source["creator"]}.items()):
        problems.append("stale_local_edit_decision")
    if review["permission"] not in contract.PERMITTED:
        problems.append("permission_not_cleared")
    if not source["creator"].strip():
        problems.append("creator_missing")
    if cue["role"] in ("evidence","chart") and (
        source["asset_class"] != "documentary_candidate" or not review["documentary_confirmed"]):
        problems.append("documentary_identity_unconfirmed")
    kind = source["details"].get("kind")
    if review["audio_use"] not in ({"mute","authorized"} if kind == "video" else {"not_applicable"}):
        problems.append("audio_policy_missing_or_inconsistent")
    return problems


def export(episode: Path, script_path: Path, out: Path, *, decision_path: Path | None = None):
    pin()
    episode, out = Path(episode).resolve(), Path(out).resolve()
    if out.is_relative_to(episode) or episode.is_relative_to(out) or out.exists():
        raise ValueError("use a fresh directory outside the episode")
    raw_script = Path(script_path).read_bytes()
    script, digest = contract.load(script_path)
    if script["kind"] != "script" or hashlib.sha256(raw_script).hexdigest() != digest:
        raise ValueError("script changed while reading")
    claims, cues = contract.validate_script(script)
    bindings, reviews = decisions(decision_path, script, digest)
    if (set(bindings)|set(reviews)) - cues.keys():
        raise ValueError("decision or binding refers to an unknown contract cue")
    library = build_library(episode)
    source_rows = contract.index(library["cues"], "cue_id")
    used = set()
    assets, reports = [], []
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".video-contract-", dir=out.parent) as tmp:
        stage = Path(tmp) / "package"
        stage.mkdir()
        (stage/"script.json").write_bytes(raw_script)
        for cid, (scene, cue) in cues.items():
            source_id = bindings.get(cid, cid)
            source = source_rows.get(source_id)
            if source is None and cue["role"] == "chart" and "chart" in scene and cid not in bindings:
                reports.append(dict(cue_id=cid, library_cue_id=None, status="inline_chart", problems=[]))
                continue
            if source_id in used:
                raise ValueError("library cue reused by more than one contract cue")
            used.add(source_id)
            review = reviews.get(cid)
            row = dict(cue_id=cid, scene_id=scene["id"], role=cue["role"], status="missing", path=None,
                       sha256=None, kind="unknown", provenance_kind="unknown", duration_s=None,
                       source_offset_s=0, source=None, credit=None, license=None, permission="uncertain",
                       audio_use="not_applicable", claims=cue["claims"])
            problems = ["library_cue_missing"]
            if source is not None:
                problems = review_reasons(source, cue, scene, claims, review)
                path = source["file"]
                try:
                    if path:
                        contract.portable(path, episode)
                except contract.ContractError:
                    problems.append("unsafe_or_missing_path")
                row.update(status="missing" if source["status"] == "MISSING_OR_BROKEN" else "review",
                           source=source["source_url"] or None, license=source["license"] or None,
                           credit=source["creator"] or None)
                if review and review["permission"] == "denied":
                    row["permission"] = "denied"
                if not problems:
                    details = source["details"]
                    original = contract.portable(path, episode)
                    # Copy only the explicitly cleared asset, into a hash-named local path.
                    suffix = original.suffix.lower()
                    relative = f"assets/{details['sha256']}{suffix}"
                    contract.portable(relative)
                    target = stage / relative
                    target.parent.mkdir(exist_ok=True)
                    shutil.copyfile(original, target)
                    if contract.file_hash(target) != details["sha256"]:
                        raise ValueError(f"{cid}: asset changed after inspection")
                    row.update(status="ready", path=relative, sha256=details["sha256"],
                               kind=details["kind"], duration_s=details["duration_seconds"],
                               source_offset_s=source["source_offset_s"], permission=review["permission"],
                               audio_use=review["audio_use"],
                               provenance_kind="documentary" if source["asset_class"] == "documentary_candidate"
                               and review["documentary_confirmed"] else "stock")
            assets.append(row)
            reports.append(dict(cue_id=cid, library_cue_id=source_id, status=row["status"],
                                problems=sorted(set(problems)), review_ref=review["review_ref"] if review else None,
                                requires_attribution=source.get("requires_attribution") if source else None,
                                original_file=source.get("file") if source else None))
        media = {k: script[k] for k in ("schema_version","episode_id","revision","language","synthetic")}
        media.update(kind="media", script_sha256=digest, assets=assets)
        (stage/"media.json").write_bytes(json_bytes(media))
        loaded, _ = contract.load(stage/"media.json")
        summary = contract.validate_pair(script, loaded, digest, root=stage)
        report = dict(contract_version=contract.VERSION, script_sha256=digest, cues=reports,
                      unused_library_cues=sorted(set(source_rows)-used), validation=summary,
                      publication_authorized=False)
        (stage/"report.json").write_bytes(json_bytes(report))
        if out.exists():
            raise ValueError("output directory already exists")
        stage.rename(out)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode-dir", type=Path, required=True)
    parser.add_argument("--script", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--decisions", type=Path)
    args = parser.parse_args(argv)
    try:
        result = export(args.episode_dir, args.script, args.output_dir, decision_path=args.decisions)
    except (ValueError, OSError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
