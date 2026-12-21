"""Offline cue inventory for the editor; never downloads or redistributes media."""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import math
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

from PIL import Image

from pipeline.licenses import assess_license
from pipeline.media_inspection import inspect_image, media_kind


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def file_digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def safe_file(root: Path, value: str) -> Path:
    part = PurePosixPath(value)
    if not value or part.is_absolute() or ".." in part.parts or any(c in value for c in ":\\\x00"):
        raise ValueError("unsafe_media_path")
    resolved = (root / part).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError("unsafe_media_path")
    return resolved


def public_url(value: str) -> str:
    try:
        parsed = urlsplit(value)
        if (parsed.scheme == "https" and parsed.hostname and parsed.username is None
                and not any(c.isspace() or c == chr(92) for c in value)):
            return value
    except ValueError:
        pass
    return ""


def seconds(value) -> float:
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError("invalid cue timing")
    val = float(value)
    if not math.isfinite(val) or val < 0:
        raise ValueError("invalid cue timing")
    return val


def index_files(rows: list[dict]) -> tuple[dict, set[str]]:
    duplicates = set()
    result = {}
    for item in rows:
        key = item.get("file")
        if not isinstance(key, str) or not key.strip():
            raise ValueError("missing file in manifest or credits")
        if key in result:
            duplicates.add(key)
        result[key] = {} if key in duplicates else item
    return result, duplicates


def inspect_local_asset(path: Path) -> dict:
    """Decode pixels, not just headers or the first half-second of a container."""
    if media_kind(path) == "image":
        result = inspect_image(path)
        if result["ok"]:
            try:
                with Image.open(path) as image:
                    image.load()
            except (OSError, ValueError):
                return {"ok": False, "error_code": "image_decode_failed"}
        return result

    # Use only the first moving video track. Audio or cover art cannot fill a cue.
    options = ["-v", "error", "-protocol_whitelist", "file"]
    try:
        probe = subprocess.run(
            ["ffprobe", *options, "-select_streams", "V:0", "-show_entries",
             "stream=width,height,codec_name,duration", "-of", "json", str(path)],
            capture_output=True, text=True, check=True, timeout=30,
        )
        stream = json.loads(probe.stdout)["streams"][0]
        decoded = subprocess.run(
            ["ffmpeg", *options, "-nostdin", "-xerror", "-i", str(path), "-map", "0:V:0",
             "-fps_mode", "passthrough", "-progress", "pipe:1", "-f", "null", "-"],
            capture_output=True, text=True, check=True, timeout=300,
        )
        progress = dict(line.split("=", 1) for line in decoded.stdout.splitlines() if "=" in line)
        duration = seconds(progress["out_time_us"]) / 1_000_000
        if stream.get("duration") not in (None, "N/A"):
            duration = min(duration, seconds(stream["duration"]))
        if decoded.stderr.strip() or probe.stderr.strip() or not duration or progress["progress"] != "end":
            raise ValueError("incomplete decode")
        return {"ok": True, "kind": "video", "codec": stream["codec_name"],
                "width": stream["width"], "height": stream["height"], "duration_seconds": duration}
    except FileNotFoundError:
        return {"ok": False, "error_code": "ffmpeg_unavailable"}
    except (subprocess.SubprocessError, ValueError, KeyError, IndexError, TypeError):
        return {"ok": False, "error_code": "video_decode_failed"}


# Narrow the shared policy locally. Substring matches like "not public domain"
# or "CC BY NC" are insufficient for this index.
KNOWN_LICENSE = re.compile(
    r"pexels license|public domain|cc0(?: 1\.0)?|"
    r"(?:cc by(?:-sa)?|creative commons attribution(?:-share ?alike)?)"
    r"(?: (?:1\.0|2\.0|2\.5|3\.0|4\.0)(?: international| unported)?)?"
)


def rights_problems(record: dict, credit: dict, media: dict) -> list[str]:
    provider, license_name = record.get("provider") or "", record.get("license") or ""
    policy = assess_license(provider, license_name)
    problems = []
    if not policy["allowed"] or not KNOWN_LICENSE.fullmatch(" ".join(license_name.lower().split())):
        problems.append("unknown_or_incompatible_license")
    if record.get("license_valid") is not True or any(
        row.get("license_valid", True) is not True for row in (credit, media)
    ):
        problems.append("license_not_validated")
    if not provider.strip() or not public_url(record.get("source_url") or ""):
        problems.append("missing_provider_or_source")
    if not credit:
        problems.append("missing_credit")
    for key in ("provider", "license", "source_url", "creator", "shot_number", "provider_asset_id"):
        mandatory = key in ("provider", "license", "source_url")
        if credit and (mandatory or key in record and key in credit) and credit.get(key) != record.get(key):
            problems.append(f"credit_{key}_mismatch")
        if key in media and media[key] != record.get(key, credit.get(key)):
            problems.append(f"edit_{key}_mismatch")
    required = policy["requires_attribution"]
    if any(row.get("requires_attribution", required) is not required for row in (record, media, credit)):
        problems.append("attribution_flag_mismatch")
    if required and (credit.get("requires_attribution") is not True or not (credit.get("creator") or "").strip()):
        problems.append("incomplete_attribution")
    return ["rights_or_credit_needs_review", *problems] if problems else []


def requires_evidence(cue: dict) -> bool:
    return bool(cue["evidence_ids"] or cue["visual_role"].strip().lower() == "evidence")


DEFAULT_TARGETS = {
    "unique_ready_assets": 30,
    "unique_ready_videos": 10,
    "unique_ready_opening_videos": 4,
    "planned_coverage_percent": 70,
    "documentary_ready_cues": 1,
}


def merge_intervals(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Measure the union so overlapping cues never inflate coverage."""
    blocks: list[tuple[float, float]] = []
    for start, end in sorted(intervals):
        if blocks and start <= blocks[-1][1]:
            left, right = blocks[-1]
            blocks[-1] = left, max(right, end)
        else:
            blocks.append((start, end))
    return blocks


def interval_seconds(intervals: list[tuple[float, float]]) -> float:
    return round(math.fsum(end - start for start, end in merge_intervals(intervals)), 6)


def cue_intervals(cues: list[dict]) -> list[list[float]]:
    return [list(pair) for pair in merge_intervals([(c["start_seconds"], c["end_seconds"]) for c in cues])]


def cue_seconds(cues: list[dict]) -> float:
    return interval_seconds([(c["start_seconds"], c["end_seconds"]) for c in cues])


def coverage_report(cues: list[dict], targets: dict[str, int] | None = None) -> dict:
    settings = {**DEFAULT_TARGETS, **(targets or {})}
    if (set(settings) != set(DEFAULT_TARGETS) or any(type(x) is not int or x < 0 for x in settings.values())
            or settings["planned_coverage_percent"] > 100):
        raise ValueError("invalid coverage targets")
    ready = [c for c in cues if c["status"] == "READY_FOR_LOCAL_EDIT"]
    by_hash = {c["details"]["sha256"]: c for c in ready}
    kinds = Counter(c["details"]["kind"] for c in by_hash.values())
    opening_videos = [c for c in ready if c["details"]["kind"] == "video" and c["start_seconds"] < 20]
    documentary = [c for c in ready if c["asset_class"] == "documentary_candidate"]
    evidence = [c for c in cues if requires_evidence(c)]
    context = [c for c in ready if not requires_evidence(c)]
    supported = [c for c in documentary if requires_evidence(c)]
    documentary_evidence = {c["cue_id"] for c in supported}
    planned_seconds, ready_seconds = cue_seconds(cues), cue_seconds(ready)
    sections = defaultdict(list)
    for c in cues:
        sections[c["section"] or "sin sección"].append(c)
    observed = {
        "unique_ready_assets": len(by_hash),
        "unique_ready_videos": kinds["video"],
        "unique_ready_opening_videos": len({c["details"]["sha256"] for c in opening_videos}),
        "planned_coverage_percent": round(100 * ready_seconds / planned_seconds, 2) if planned_seconds else 0,
        "documentary_ready_cues": len(documentary),
    }
    groups = []
    for section, items in sections.items():
        selected = [c for c in items if c["status"] == "READY_FOR_LOCAL_EDIT"]
        groups.append({
            "section": section, "planned_cues": len(items), "ready_cues": len(selected),
            "planned_seconds": cue_seconds(items), "ready_seconds": cue_seconds(selected),
            "open_cue_ids": [c["cue_id"] for c in items if c["status"] != "READY_FOR_LOCAL_EDIT"],
        })
    return {
        "meaning": "editorial planning only; targets do not change episode, asset or publication status",
        "unique_ready_by_type": dict(sorted(kinds.items())),
        "ready_by_role": dict(sorted(Counter(c["visual_role"] or "sin rol" for c in ready).items())),
        "planned_cue_seconds": planned_seconds, "ready_cue_seconds": ready_seconds,
        "intervals": {
            "planned": cue_intervals(cues), "ready": cue_intervals(ready),
            "context_ready": cue_intervals(context), "evidence_planned": cue_intervals(evidence),
            "evidence_ready": cue_intervals(supported),
        },
        "context_ready_seconds": cue_seconds(context),
        "evidence_planned_seconds": cue_seconds(evidence),
        "evidence_ready_seconds": cue_seconds(supported),
        "ready_opening_video_seconds": interval_seconds(
            [(c["start_seconds"], min(20, c["end_seconds"])) for c in opening_videos]
        ),
        "evidence_cues": len(evidence), "documentary_ready_evidence_cues": len(documentary_evidence),
        "evidence_cues_without_ready_documentary": [
            c["cue_id"] for c in evidence if c["cue_id"] not in documentary_evidence
        ],
        "sections": groups,
        "targets": {k: {"observed": seen, "target": settings[k], "gap": round(max(0, settings[k] - seen), 2)}
                    for k, seen in observed.items()},
    }


def build_library(episode: Path, targets: dict[str, int] | None = None) -> dict:
    edit = read_json(episode / "edit_manifest.json")
    entries = read_json(episode / "manifest.json")
    credits_root = read_json(episode / "credits.json")
    if (not isinstance(entries, list) or not isinstance(credits_root, dict)
            or not isinstance(credits_root.get("entries"), list)
            or not isinstance(edit, dict) or not isinstance(edit.get("timeline"), list)):
        raise ValueError("unexpected media manifest/credits shape")
    manifest, duplicate_files = index_files(entries)
    credits, duplicate_credits = index_files(credits_root["entries"])
    cue_counts = Counter(seg.get("cue_id") for seg in edit["timeline"])
    used_files = set()
    checked = {}
    cues = []
    for segment in edit["timeline"]:
        cue = segment.get("cue_id")
        if not cue:
            if segment.get("mode") == "media" or (segment.get("media") or {}).get("file"):
                raise ValueError("missing cue_id in editing timeline")
            continue
        media = segment.get("media") or {}
        name = media.get("file") or ""
        record = manifest.get(name, {})
        credit = credits.get(name, {})
        if name:
            used_files.add(name)
        evidence_ids = (segment.get("section") or {}).get("evidence_ids") or []
        direction = segment.get("director") or {}
        role = direction.get("visual_role") or ""
        start, end = (seconds(segment[k]) for k in ("start_seconds", "end_seconds"))
        if end <= start:
            raise ValueError("cue must end after start")
        provider = record.get("provider") or ""
        license_name = record.get("license") or ""
        source = public_url(record.get("source_url") or "")
        provenance = record.get("media_provenance") or {}
        provider_key = provider.strip().lower()
        is_placeholder = (provider_key.startswith("generated_fallback")
                          or provider_key in {"offline", "local_fallback", "generated_offline", "offline_fallback"}
                          or bool(record.get("placeholder") or media.get("placeholder")))
        host = urlsplit(source).hostname or ""
        stock = (provider_key in {"pexels", "pixabay", "unsplash", "stock"}
                 or record.get("asset_class") in {"stock", "stock_or_context"}
                 or any(host == domain or host.endswith("." + domain)
                        for domain in ("pexels.com", "pixabay.com", "unsplash.com")))
        document = bool(not stock and not is_placeholder and provenance.get("relation") == "exact"
                        and str(provenance.get("source_asset_id") or "").strip() and source)
        cls = "stock_or_context" if record else "unresolved"
        if is_placeholder:
            cls = "placeholder"
        elif document:
            cls = "documentary_candidate"
        problems = []
        results = {}
        offset = 0.0
        if cue_counts[cue] > 1:
            problems.append("duplicate_cue_id")
        if name in duplicate_files:
            problems.append("duplicate_manifest_file")
        if any(row.get("cue_id", cue) != cue for row in (record, credit, media)):
            problems.append("cue_id_mismatch")
        if any(key in record and key in segment and record[key] != segment[key]
               for key in ("shot_number", "start_seconds", "end_seconds")):
            problems.append("manifest_segment_mismatch")
        if not name or not record:
            problems.append("no_manifest_asset")
        if name:
            try:
                path = safe_file(episode, name)
                if path.is_file() and path.stat().st_size:
                    if name not in checked:
                        inspected = inspect_local_asset(path)
                        digest = file_digest(path) if inspected.get("ok") else None
                        checked[name] = (inspected, digest, path.stat().st_size)
                    inspection, digest, size = checked[name]
                    results = {
                        "sha256": digest, "bytes": size, "kind": inspection.get("kind"),
                        "width": inspection.get("width"), "height": inspection.get("height"),
                        "duration_seconds": inspection.get("duration_seconds"), "codec": inspection.get("codec"),
                    }
                    if not inspection.get("ok"):
                        problems.append(inspection.get("error_code") or "decode_failed")
                    else:
                        rows = (record, media, credit)
                        if any("asset_type" in row and row["asset_type"] != inspection["kind"] for row in rows):
                            problems.append("media_type_mismatch")
                        if any(row[key] != digest for row in rows for key in ("rendition_id", "sha256") if key in row):
                            problems.append("recorded_hash_mismatch")
                        if inspection["kind"] == "video":
                            try:
                                offsets = {seconds(row["original_offset_seconds"]) for row in rows
                                           if "original_offset_seconds" in row}
                                if len(offsets) > 1:
                                    raise ValueError("inconsistent offsets")
                                offset = next(iter(offsets), 0)
                                if inspection["duration_seconds"] + 1e-6 < end - start + offset:
                                    problems.append("clip_too_short_for_cue")
                            except (ValueError, TypeError):
                                problems.append("invalid_clip_offset")
                else:
                    problems.append("asset_file_missing")
            except (ValueError, OSError):
                problems.append("unreadable_or_unsafe_media_path")
        technical_problem = bool(problems)
        if name in duplicate_credits:
            problems.append("duplicate_credit_file")
        if record:
            problems.extend(rights_problems(record, credit, media))
            if "evidence_ids" in record and record["evidence_ids"] != evidence_ids:
                problems.append("evidence_ids_mismatch")
            if is_placeholder:
                problems.append("placeholder_never_edit_ready")
            if (evidence_ids or role.strip().lower() == "evidence") and not document:
                problems.append("generic_media_not_documentary_evidence")
            if results.get("sha256") and min(results["width"], results["height"]) < 720:
                problems.append("below_720_short_edge")
            if (any(media.get(key, True) is not True for key in ("usable_for_edit", "available", "file_exists"))
                    or media.get("blockers")):
                problems.append("edit_manifest_not_usable")
        state = "MISSING_OR_BROKEN" if technical_problem else "REVIEW" if problems else "READY_FOR_LOCAL_EDIT"
        cues.append({
            "cue_id": cue, "start_seconds": start, "end_seconds": end, "section": (segment.get("section") or {}).get("section_key", ""),
            "script_excerpt": (segment.get("script_anchor") or {}).get("excerpt", ""),
            "intent": direction.get("intent") or "", "visual_role": role,
            "evidence_ids": evidence_ids, "status": state, "asset_class": cls, "problems": problems,
            "file": name, "provider": provider, "source_url": source, "license": license_name,
            "source_offset_s": offset,
            "creator": record.get("creator") or credit.get("creator") or "",
            "requires_attribution": credit.get("requires_attribution"), "details": results,
        })
    by_digest = defaultdict(list)
    for cue in cues:
        sha = cue["details"].get("sha256")
        if sha:
            by_digest[sha].append(cue["cue_id"])
    # A repeated file under a new name must not escape the review applied to its peers.
    for cue in cues:
        sha = cue["details"].get("sha256")
        if sha and len(by_digest[sha]) > 1:
            cue["problems"].append("duplicate_physical_media")
            if cue["status"] == "READY_FOR_LOCAL_EDIT":
                cue["status"] = "REVIEW"
    return {
        "schema_version": 1, "episode_date": edit.get("episode_date"), "timing": edit.get("timing", {}),
        "contains_media_bytes": False, "decision_scope": "internal editorial triage, not publication or redistribution authorization",
        "summary": {"cues": len(cues), "status": dict(sorted(Counter(x["status"] for x in cues).items())),
                    "asset_class": dict(sorted(Counter(x["asset_class"] for x in cues).items())),
                    "verified_physical_files": sum(bool(x[1]) for x in checked.values()),
                    "unassigned_manifest_files": sorted(set(manifest) - used_files),
                    "reused_physical_media": [{"sha256": k, "cue_ids": v} for k, v in sorted(by_digest.items()) if len(v) > 1],
                    "problems": dict(sorted(Counter(p for x in cues for p in x["problems"]).items()))},
        "coverage": coverage_report(cues, targets),
        "cues": cues,
    }


def render_html(data: dict) -> str:
    e = lambda x: html.escape(str(x if x is not None else ""))  # noqa: E731
    bins = defaultdict(list)
    for cue in data["cues"]:
        bins[cue["status"]].append(cue)
    coverage = data["coverage"]
    labels = {
        "unique_ready_assets": "Archivos únicos listos",
        "unique_ready_videos": "Clips únicos listos",
        "unique_ready_opening_videos": "Clips únicos listos en 0–20 s",
        "planned_coverage_percent": "Cobertura de segundos planeados (%)",
        "documentary_ready_cues": "Cues con candidato documental listo",
    }
    body = [
        "<h2>Cobertura y variedad</h2><p>Metas orientativas para buscar material; no son un gate de producción.</p>",
        "<ul>",
    ]
    for key, metric in coverage["targets"].items():
        body.append(f'<li>{e(labels[key])}: {metric["observed"]:g} / {metric["target"]:g}; faltan {metric["gap"]:g}</li>')
    body.append("</ul>")
    body.append(f'<p>Material listo: {coverage["ready_cue_seconds"]:g} s de '
                f'{coverage["planned_cue_seconds"]:g} s planeados; '
                f'{coverage["documentary_ready_evidence_cues"]} de {coverage["evidence_cues"]} '
                "cues ligados a evidencia tienen candidato documental listo.</p>")
    body.append(f'<p>Contexto listo: {coverage["context_ready_seconds"]:g} s. '
                f'Evidencia documental candidata: {coverage["evidence_ready_seconds"]:g} de '
                f'{coverage["evidence_planned_seconds"]:g} s. Las categorías pueden solaparse.</p>')
    body.append("<h3>Por sección</h3><ul>")
    for row in coverage["sections"]:
        body.append(f'<li>{e(row["section"])}: {row["ready_cues"]}/{row["planned_cues"]} cues, '
                    f'{row["ready_seconds"]:g}/{row["planned_seconds"]:g} s</li>')
    body.append("</ul>")
    for key, title in (("READY_FOR_LOCAL_EDIT", "Para considerar en edición local"), ("REVIEW", "Revisión editorial o de derechos"), ("MISSING_OR_BROKEN", "Falta un archivo utilizable")):
        body.append(f"<h2>{title} ({len(bins[key])})</h2>")
        for c in bins[key]:
            source = f'<a href="{e(c["source_url"])}">Ficha de origen</a>' if c["source_url"] else ""
            body.append(f'<article><h3>{e(c["cue_id"])} · {c["start_seconds"]:g}–{c["end_seconds"]:g}s · {e(c["section"])}</h3>'
                        f'<p>{e(c["script_excerpt"])}</p><p>{e(c["intent"])}</p>'
                        f'<p>{e(c["asset_class"])} · {e(c["provider"])} · {e(c["license"])} {source}</p>'
                        f'<code>{e(c["file"])}</code><p>{e(", ".join(c["problems"]))}</p></article>')
    return ('<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<style>body{font:1rem system-ui;max-width:62rem;margin:2rem auto;padding:0 1rem;color:#162734}'
            'article{border:1px solid #cbd5e1;border-radius:.5rem;margin:.7em 0;padding:0 1rem} code{overflow-wrap:anywhere} a{color:#075985}</style>'
            f'<title>Biblioteca de edición {e(data["episode_date"])}</title><h1>Biblioteca de edición · {e(data["episode_date"])}</h1>'
            '<p>Índice para edición local. No incluye copias de media. Los tiempos son estimados antes de grabar; '
            'un estado listo no autoriza publicación, redistribución ni uso de audio de origen.</p>' + "".join(body) + '</html>')


def export(episode: Path, out: Path, targets: dict[str, int] | None = None) -> dict:
    bundle = build_library(episode, targets)
    if out.resolve().is_relative_to(episode.resolve()):
        raise ValueError("use an output directory outside the canonical episode")
    if out.exists():
        raise ValueError("output directory already exists; use a fresh directory")
    out.mkdir(parents=True)
    (out / "index.html").write_text(render_html(bundle), encoding="utf-8")
    (out / "library.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    fields = ["cue_id", "status", "asset_class", "section", "start_seconds", "end_seconds", "file",
              "provider", "license", "source_url", "script_excerpt", "intent", "problems"]
    with (out / "cues.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for c in bundle["cues"]:
            row = {k: c[k] for k in fields}
            row["problems"] = " | ".join(row["problems"])
            # Treat source-authored fields as data when opened in Excel.
            for key, value in row.items():
                if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                    row[key] = "'" + value
            writer.writerow(row)
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    for key, default in DEFAULT_TARGETS.items():
        parser.add_argument("--target-" + key.replace("_", "-"), type=int, default=default)
    args = parser.parse_args()
    targets = {key: getattr(args, f"target_{key}") for key in DEFAULT_TARGETS}
    try:
        result = export(args.episode_dir, args.output_dir, targets)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({**result["summary"], "coverage": result["coverage"]}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
