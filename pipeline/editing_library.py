"""Offline cue inventory for the editor; never downloads or redistributes media."""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import math
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

from pipeline.licenses import assess_license
from pipeline.media_inspection import inspect_media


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
        if parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password:
            return value
    except ValueError:
        pass
    return ""


def seconds(value) -> float:
    val = float(value)
    if not math.isfinite(val) or val < 0:
        raise ValueError("invalid cue timing")
    return val


def index_unique(rows: list[dict], field: str) -> dict:
    result = {}
    for item in rows:
        key = item.get(field)
        if not key or key in result:
            raise ValueError(f"missing/duplicate {field} in manifest")
        result[key] = item
    return result


DEFAULT_TARGETS = {
    "unique_ready_assets": 30,
    "unique_ready_videos": 10,
    "unique_ready_opening_videos": 4,
    "planned_coverage_percent": 70,
    "documentary_ready_cues": 1,
}


def interval_seconds(intervals: list[tuple[float, float]]) -> float:
    """Measure the union so overlapping cues never inflate coverage."""
    blocks: list[tuple[float, float]] = []
    for start, end in sorted(intervals):
        if blocks and start <= blocks[-1][1]:
            left, right = blocks[-1]
            blocks[-1] = left, max(right, end)
        else:
            blocks.append((start, end))
    return round(sum(end - start for start, end in blocks), 2)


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
    evidence = [c for c in cues if c["evidence_ids"] or c["visual_role"] == "evidence"]
    documentary_evidence = {c["cue_id"] for c in documentary if c["evidence_ids"] or c["visual_role"] == "evidence"}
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
    if not isinstance(entries, list) or not isinstance(credits_root.get("entries"), list):
        raise ValueError("unexpected media manifest/credits shape")
    manifest = index_unique(entries, "file")
    credits = index_unique(credits_root["entries"], "file")
    seen_cues = set()
    used_files = set()
    checked = {}
    cues = []
    for segment in edit["timeline"]:
        cue = segment.get("cue_id")
        if not cue:
            continue
        if cue in seen_cues:
            raise ValueError("duplicate cue_id in editing timeline")
        seen_cues.add(cue)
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
        provider = record.get("provider") or media.get("provider") or ""
        license_name = record.get("license") or media.get("license") or ""
        source = public_url(record.get("source_url") or media.get("source_url") or "")
        provenance = record.get("media_provenance") or {}
        is_placeholder = provider.startswith("generated_fallback") or provider in {"offline", "local_fallback", "generated_offline", "offline_fallback"} or bool(record.get("placeholder"))
        document = bool(provenance.get("relation") == "exact" and provenance.get("source_asset_id") and source)
        cls = "placeholder" if is_placeholder else "documentary_candidate" if document else "stock_or_context" if record else "unresolved"
        problems = []
        results = {}
        if not name or not record:
            problems.append("no_manifest_asset")
        if name:
            try:
                path = safe_file(episode, name)
                if path.is_file() and path.stat().st_size:
                    if name not in checked:
                        inspected = inspect_media(path)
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
                    if inspection.get("ok") and record.get("asset_type") and record["asset_type"] != inspection.get("kind"):
                        problems.append("media_type_mismatch")
                    expected = record.get("rendition_id") or record.get("sha256")
                    if expected and digest != expected:
                        problems.append("recorded_hash_mismatch")
                    duration = inspection.get("duration_seconds")
                    if inspection.get("ok") and inspection.get("kind") == "video" and (duration or 0) + 0.1 < (end - start) + seconds(record.get("original_offset_seconds") or 0):
                        problems.append("clip_too_short_for_cue")
                else:
                    problems.append("asset_file_missing")
            except (ValueError, OSError):
                problems.append("unreadable_or_unsafe_media_path")
        technical_problem = bool(problems)
        credit_matches = credit and credit.get("provider") == provider and credit.get("license") == license_name and (not source or public_url(credit.get("source_url") or "") == source)
        if record:
            if not assess_license(provider, license_name)["allowed"] or record.get("license_valid") is not True or not credit_matches or (not source and not is_placeholder):
                problems.append("rights_or_credit_needs_review")
            if is_placeholder:
                problems.append("placeholder_never_edit_ready")
            if (evidence_ids or role == "evidence") and not document:
                problems.append("generic_media_not_documentary_evidence")
            if results.get("width") and results.get("height") and min(results["width"], results["height"]) < 720:
                problems.append("below_720_short_edge")
            if media.get("usable_for_edit") is False:
                problems.append("edit_manifest_not_usable")
        state = "MISSING_OR_BROKEN" if technical_problem else "REVIEW" if problems else "READY_FOR_LOCAL_EDIT"
        cues.append({
            "cue_id": cue, "start_seconds": start, "end_seconds": end, "section": (segment.get("section") or {}).get("section_key", ""),
            "script_excerpt": (segment.get("script_anchor") or {}).get("excerpt", ""),
            "intent": direction.get("intent") or "", "visual_role": role,
            "evidence_ids": evidence_ids, "status": state, "asset_class": cls, "problems": problems,
            "file": name, "provider": provider, "source_url": source, "license": license_name,
            "creator": record.get("creator") or credit.get("creator") or "",
            "requires_attribution": credit.get("requires_attribution"), "details": results,
        })
    by_digest = defaultdict(list)
    for cue in cues:
        sha = cue["details"].get("sha256")
        if sha:
            by_digest[sha].append(cue["cue_id"])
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
