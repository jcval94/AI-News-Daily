"""Offline structural and cross-document validation for video-contract 1.0.0.

Validates data and files; does not authenticate human approvals or grant rights.
No imports from the producing or consuming repositories.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERSION = "1.0.0"
PERMITTED = {"authorized", "own", "public_domain", "licensed"}
CRITICAL = {"cifra", "revelacion", "cita"}


class ContractError(ValueError):
    pass


def reject(message):
    raise ContractError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            reject(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    raw = Path(path).read_bytes()
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                          parse_constant=lambda x: reject(f"nonfinite number: {x}"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        reject(f"invalid JSON: {exc}")
    return data, hashlib.sha256(raw).hexdigest()


def is_type(value, name):
    return {
        "object": lambda: isinstance(value, dict),
        "array": lambda: isinstance(value, list),
        "string": lambda: isinstance(value, str),
        "boolean": lambda: isinstance(value, bool),
        "null": lambda: value is None,
        "integer": lambda: type(value) is int,
        "number": lambda: type(value) in (int, float) and
                          (type(value) is int or math.isfinite(value)),
    }[name]()


def structural(value, rule, loc="$"):
    """Evaluate the explicit JSON Schema subset emitted by create_schema.py."""
    if "oneOf" in rule:
        matches = []
        errors = []
        for choice in rule["oneOf"]:
            try:
                structural(value, choice, loc)
                matches.append(choice)
            except ContractError as exc:
                errors.append(str(exc))
        if len(matches) != 1:
            reject(f"{loc}: expected one schema branch; " + " | ".join(errors))
        return
    if "type" in rule:
        types = rule["type"] if isinstance(rule["type"], list) else [rule["type"]]
        if not any(is_type(value, t) for t in types):
            reject(f"{loc}: wrong type, expected {types}")
    if "enum" in rule and value not in rule["enum"]:
        reject(f"{loc}: invalid enum value")
    if isinstance(value, str):
        if len(value) < rule.get("minLength", 0) or not value.strip():
            reject(f"{loc}: empty string")
        if "pattern" in rule and not re.fullmatch(rule["pattern"], value):
            reject(f"{loc}: invalid pattern")
    if type(value) in (int, float):
        if type(value) is float and not math.isfinite(value):
            reject(f"{loc}: nonfinite number")
        if value < rule.get("minimum", -math.inf):
            reject(f"{loc}: below minimum")
    if isinstance(value, dict):
        fields = rule.get("properties", {})
        missing = set(rule.get("required", ())) - value.keys()
        if missing:
            reject(f"{loc}: missing {sorted(missing)}")
        if rule.get("additionalProperties") is False and value.keys() - fields.keys():
            reject(f"{loc}: unknown fields {sorted(value.keys() - fields.keys())}")
        for key in value.keys() & fields.keys():
            structural(value[key], fields[key], f"{loc}.{key}")
    if isinstance(value, list):
        if not rule.get("minItems", 0) <= len(value) <= rule.get("maxItems", math.inf):
            reject(f"{loc}: invalid array length")
        for index, item in enumerate(value):
            structural(item, rule["items"], f"{loc}[{index}]")


def index(rows, key):
    result = {}
    for row in rows:
        val = row[key]
        if val in result:
            reject(f"duplicate {key}: {val}")
        result[val] = row
    return result


def refs(rows, claims, loc):
    found = set()
    for row in rows:
        key = row["id"]
        if key in found:
            reject(f"{loc}: duplicate claim {key}")
        if key not in claims:
            reject(f"{loc}: orphan claim {key}")
        if row["revision"] != claims[key]["revision"]:
            reject(f"{loc}: stale claim revision {key}")
        found.add(key)
    return found


def portable(path, root=None):
    """Accept only portable relative paths; resolve and contain symlinks when checking files."""
    parts = path.split("/")
    if any(not p or p in (".", "..") or p.endswith((" ", ".")) or
           re.search(r'[\\:*?"<>|%\x00-\x1f\x7f]', p) or
           re.fullmatch(r"(con|prn|aux|nul|com[1-9]|lpt[1-9])", p.split(".")[0], re.I)
           for p in parts):
        reject(f"unsafe/nonportable path: {path!r}")
    if root is None:
        return None
    root = Path(root).resolve()
    candidate = root.joinpath(*parts).resolve()
    if not candidate.is_relative_to(root) or not candidate.is_file():
        reject(f"missing or escaping local file: {path!r}")
    return candidate


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_script(doc, *, edit=False):
    claims = index(doc["claims"], "id")
    for claim in claims.values():
        if claim["status"] == "blocked" and claim["allowed_use"] != "none":
            reject(f"blocked claim has allowed use: {claim['id']}")
    scenes = index(doc["scenes"], "id")
    cues = {}
    last = {}
    for scene in scenes.values():
        sid = scene["id"]
        if scene["anchor"] not in scene["narration"]:
            reject(f"{sid}: anchor must be a literal excerpt of narration")
        for axis, times in scene["times"].items():
            a, b = times
            if not a < b or a < last.get(axis, 0):
                reject(f"{sid}: invalid or overlapping {axis} interval")
            last[axis] = b
        if "montage" in scene["times"] and "first_cut" not in scene["times"]:
            reject(f"{sid}: montage requires first_cut")
        claim_ids = refs(scene["claims"], claims, sid)
        if scene["intention"] in CRITICAL and not claim_ids:
            reject(f"{sid}: critical scene without claims")
        if edit:
            for cid in claim_ids:
                if claims[cid]["status"] != "verified" or claims[cid]["allowed_use"] != "editorial":
                    reject(f"{sid}: claim not eligible for editorial use: {cid}")
        if "chart" in scene:
            table = scene["chart"]["tabla"]
            if any(len(row) != len(table[0]) for row in table):
                reject(f"{sid}: ragged chart table")
            if not claim_ids:
                reject(f"{sid}: chart without claims")
        for cue in scene["cues"]:
            cid = cue["id"]
            if cid in cues:
                reject(f"duplicate cue id: {cid}")
            linked = refs(cue["claims"], claims, cid)
            if not linked <= claim_ids:
                reject(f"{cid}: cue claims outside scene")
            if cue["role"] in ("evidence", "chart") and not linked:
                reject(f"{cid}: evidence/chart cue without claims")
            axis = scene["times"].get("first_cut", scene["times"]["estimated"])
            if ("offset_s" in cue) != ("duration_s" in cue):
                reject(f"{cid}: cue needs both offset_s and duration_s")
            if "duration_s" in cue and (cue["duration_s"] <= 0 or
                    cue["offset_s"] + cue["duration_s"] > axis[1] - axis[0] + 1e-6):
                reject(f"{cid}: cue outside scene")
            cues[cid] = (scene, cue)
    for cid, (scene, cue) in cues.items():
        alt = cue["alternative_cue_id"]
        if alt is None:
            continue
        if alt not in cues or alt == cid:
            reject(f"{cid}: orphan or self alternative")
        alt_scene, other = cues[alt]
        # Single-hop explicit alternatives; no cycles, role substitutions or cross-scene use.
        if (scene["id"] != alt_scene["id"] or other["alternative_cue_id"] is not None
            or other["role"] != cue["role"] or other["required"]
            or any(other.get(k) != cue.get(k) for k in ("offset_s", "duration_s"))
            or refs(other["claims"], claims, alt) != refs(cue["claims"], claims, cid)):
            reject(f"{cid}: incompatible alternative")
    budget = doc["budget"]
    if budget["mode"] == "offline" and (budget["max_api_calls"] or budget["cost_limit"]):
        reject("offline budget permits expenditure")
    if budget["cost_actual"] is not None and budget["cost_actual"] > budget["cost_limit"]:
        reject("budget exceeded")
    return claims, cues


def validate_media(doc, *, root=None):
    assets = index(doc["assets"], "cue_id")
    for cid, asset in assets.items():
        path = asset["path"]
        if path is not None:
            portable(path)
        if asset["status"] != "ready":
            continue
        if (asset["permission"] not in PERMITTED or any(asset[k] is None for k in
                 ("path", "sha256", "source", "credit", "license")) or asset["kind"] == "unknown"):
            reject(f"{cid}: ready asset without clear permission or provenance")
        if asset["role"] in ("evidence", "chart") and asset["provenance_kind"] not in ("documentary", "original"):
            reject(f"{cid}: stock/unknown provenance cannot support evidence")
        if asset["kind"] in ("video", "audio"):
            if asset["duration_s"] is None or not asset["source_offset_s"] < asset["duration_s"]:
                reject(f"{cid}: invalid media duration/offset")
        elif asset["source_offset_s"] or asset["audio_use"] != "not_applicable":
            reject(f"{cid}: static asset with audio/offset")
        if asset["kind"] in ("video", "audio") and asset["audio_use"] == "not_applicable":
            reject(f"{cid}: audio policy must be explicit")
        if root is not None and file_hash(portable(path, root)) != asset["sha256"]:
            reject(f"{cid}: asset hash mismatch")
    return assets


def validate_pair(script, media, script_sha256, *, root=None, edit=False):
    for field in ("episode_id", "revision", "language", "synthetic", "schema_version"):
        if script[field] != media[field]:
            reject(f"media refers to another script {field}")
    if media["script_sha256"] != script_sha256:
        reject("stale media: script SHA-256 mismatch")
    claims, cues = validate_script(script, edit=edit)
    if edit and root is None:
        reject("edit validation requires a local media root")
    assets = validate_media(media, root=root)
    for cid, asset in assets.items():
        if cid not in cues:
            reject(f"{cid}: orphan media cue")
        scene, cue = cues[cid]
        if asset["scene_id"] != scene["id"] or asset["role"] != cue["role"]:
            reject(f"{cid}: scene/role mismatch")
        if refs(asset["claims"], claims, cid) != refs(cue["claims"], claims, cid):
            reject(f"{cid}: claim bindings mismatch")
        if asset["status"] == "ready" and asset["kind"] in ("video", "audio"):
            axis = scene["times"].get("first_cut", scene["times"]["estimated"])
            if asset["duration_s"] - asset["source_offset_s"] + 1e-6 < cue.get("duration_s", axis[1] - axis[0]):
                reject(f"{cid}: clip shorter than scene")
    def ready(cid):
        scene, cue = cues[cid]
        asset = assets.get(cid)
        return (asset is not None and asset["status"] == "ready") or (
            cue["role"] == "chart" and "chart" in scene and asset is None)
    if edit:
        for cid, (_, cue) in cues.items():
            alt = cue["alternative_cue_id"]
            if cue["required"] and not ready(cid) and not (alt is not None and ready(alt)):
                reject(f"{cid}: required cue unresolved")
    return {"scenes": len(script["scenes"]), "cues": len(cues), "assets": len(assets),
            "ready_assets": sum(x["status"] == "ready" for x in assets.values()),
            "unresolved_required": [cid for cid, (_, c) in cues.items() if c["required"] and
                 not ready(cid) and not (c["alternative_cue_id"] and ready(c["alternative_cue_id"]))]}


def load(path):
    doc, digest = read_json(path)
    schema, _ = read_json(HERE / "schema.json")
    structural(doc, schema)
    return doc, digest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("--media", type=Path)
    parser.add_argument("--asset-root", type=Path, help="defaults to media JSON directory")
    parser.add_argument("--mode", choices=("draft", "edit"), default="draft")
    args = parser.parse_args(argv)
    try:
        script, digest = load(args.script)
        if script["kind"] != "script":
            reject("first document must be script")
        edit = args.mode == "edit"
        if args.media:
            media, _ = load(args.media)
            if media["kind"] != "media":
                reject("second document must be media")
            report = validate_pair(script, media, digest, root=args.asset_root or args.media.parent, edit=edit)
        else:
            if edit:
                reject("edit validation requires the bound media document")
            validate_script(script)
            report = {"scenes": len(script["scenes"])}
        print(json.dumps({"valid": True, "mode": args.mode, "script_sha256": digest,
                          "contract_version": VERSION, "publication_authorized": False, **report}, ensure_ascii=False))
        return 0
    except (ContractError, OSError, RecursionError) as exc:
        print(json.dumps({"valid": False, "error": str(exc), "publication_authorized": False}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.exit(main())
