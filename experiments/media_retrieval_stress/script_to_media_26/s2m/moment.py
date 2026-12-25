"""La frase dentro del video: recorre un video largo entero y se queda con los tramos que muestran lo que dice la frase.

La primera ronda miraba 36 fotogramas repartidos y elegía con la descripción general del caso. Por eso del Santa Helena
tomó la montaña antes de la erupción. Aquí cada frase trae qué debe verse y qué no, y se mira un fotograma cada pocos segundos.
El video se recorre en su copia chica y el tramo elegido se corta de la mejor copia, sin bajarla completa.
"""
from __future__ import annotations

import hashlib
import shutil
import urllib.parse
from pathlib import Path

from . import av
from .run_case import EXT, media_url
from .web import MEDIA_HOSTS, UA, allowed

STEP, LENGTH = 3.0, 10.0


def frames(path: Path, folder: Path, step: float = STEP) -> list[tuple[float, Path]]:
    folder.mkdir(parents=True, exist_ok=True)
    r = av.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *av.SAFE, "-i", path, "-vf", f"fps=1/{step:g}:round=down:start_time=0,scale=336:-2", "-q:v", "4", folder / "%05d.jpg"], 1500)
    shots = sorted(folder.glob("*.jpg"))
    if not shots:
        raise ValueError("no se pudo recorrer el video: " + r.stderr[-160:])
    return [(i * step, p) for i, p in enumerate(shots)]


def windows(scored: list[tuple[float, float]], length: float = LENGTH, top: int = 3) -> list[tuple[float, float]]:
    """Los mejores tramos sin encimarse: (inicio, valor). El valor es la media de los fotogramas del tramo."""
    options = []
    for start, _ in scored:
        inside = [v for t, v in scored if start - .01 <= t <= start + length + .01]
        if len(inside) >= 3:
            options.append((start, sum(inside) / len(inside)))
    chosen = []
    for start, value in sorted(options, key=lambda x: -x[1]):
        if all(abs(start - s) >= length for s, _ in chosen):
            chosen.append((start, value))
        if len(chosen) == top:
            break
    return chosen


def cut(source: str | Path, start: float, length: float, out: Path, mute: bool) -> None:
    remote = isinstance(source, str)
    reach = ["-user_agent", UA, "-protocol_whitelist", "https,tls,tcp,crypto,httpproxy"] if remote else av.SAFE
    if remote:
        allowed(source, MEDIA_HOSTS)
    sound = ["-an"] if mute else ["-map", "0:a:0?", "-c:a", "aac", "-b:a", "128k", "-ac", "2"]
    r = av.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *reach, "-ss", f"{start:.3f}", "-i", source, "-t", f"{length:.3f}", "-map", "0:v:0", *sound,
                "-vf", "scale=-2:'min(1080,ih)',format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-movflags", "+faststart", "-map_metadata", "-1", out], 900)
    if r.returncode or not out.exists():
        raise ValueError("no se pudo cortar el tramo: " + r.stderr[-160:].replace("https://", ""))


def copies(web, cand: dict, limit: int) -> tuple[str, str | None]:
    """(copia chica para recorrer, copia buena para cortar). La segunda es None si conviene cortar de la chica."""
    best = cand.get("media_url")
    small = [d for d in cand.get("derivatives") or [] if d.get("height") and 200 <= d["height"] <= 480 and "vp9" in str(d.get("type"))]
    if cand["provider"] == "commons" and small and best:
        return min(small, key=lambda d: d["height"])["src"], best
    if best and cand["provider"].startswith("archive"):       # ya se bajó en la primera ronda: es el mismo archivo
        return best, None
    return media_url(web, cand, limit), None


def run(case, spec: dict, cands: dict, eyes) -> list[str]:
    """Una frase contra varios videos. Devuelve los recursos nuevos, del mejor al peor."""
    done, found, base = [], [], case.tmp / f"frase-{spec['moment']}"
    limit = case.config["max_bytes"]["video"]
    for key in spec["videos"]:
        cand = cands.get(key)
        if not cand or cand["rights"]["status"] != "eligible":
            done.append({"video": key, "ok": False, "why": "no está entre los candidatos o su licencia no está clara"})
            continue
        try:
            scan, best = copies(case.web, cand, limit)
            raw = case.tmp / (hashlib.sha256(key.encode()).hexdigest()[:12] + EXT["video"])
            if not raw.exists():
                case.web.download(scan, raw, limit, wall=600)
            shots = frames(raw, base / raw.stem)
            scores = eyes.score([p for _, p in shots], spec["look_for"], spec["not"])
            rows = [(t, 0.0 if min(av.luma(p)[1], 99) < 6 else s["positive"]) for (t, p), s in zip(shots, scores)]
            for start, value in windows(rows, top=2):
                found.append({"key": key, "start": start, "value": round(value, 3), "raw": raw, "best": best, "cand": cand, "shots": shots, "scores": scores})
            done.append({"video": key, "ok": True, "frames": len(shots)})
        except Exception as error:
            done.append({"video": key, "ok": False, "why": f"{type(error).__name__}: {error}"[:200]})
    made, assets = [], case.state["assets"]
    for hit in sorted(found, key=lambda h: -h["value"])[:spec.get("top", 3)]:
        number = max([int(a["asset_id"][-2:]) for a in assets if a["modality"] == "video"] or [0]) + 1
        name, cand = f"{case.scene['scene_id']}-v{number:02d}", hit["cand"]
        clip = case.folder / "media" / f"{name}.mp4"
        try:
            try:
                cut(hit["best"] or hit["raw"], hit["start"], LENGTH, clip, spec.get("mute", False))
                served = "original"
            except ValueError:
                cut(hit["raw"], hit["start"], LENGTH, clip, spec.get("mute", False))
                served = "copia chica"
            info, near = av.probe(clip), [(t, p, s) for (t, p), s in zip(hit["shots"], hit["scores"]) if hit["start"] - 6 <= t <= hit["start"] + LENGTH + 6]
            av.sheet([(f"{'>> ' if hit['start'] - .01 <= t <= hit['start'] + LENGTH + .01 else ''}{t:.0f}s {s['positive']:.2f} {s['label']}", p) for t, p, s in near], case.folder / "sheets" / f"{name}.jpg")
            assets.append({"asset_id": name, "candidate_id": hit["key"], "scene_id": case.scene["scene_id"], "modality": "video", "provider": cand["provider"], "found_by": "F", "query": cand.get("query"), "origin": "automatic",
                           "state": "TECHNICALLY_VALID", "identity_in_text": True, "phrase_searched": spec["phrase"],
                           **{k: cand.get(k) for k in ("title", "description", "creator", "date", "source_url", "license_raw", "license_url", "credit", "restrictions", "media_url")}, "rights": cand["rights"],
                           "bytes": clip.stat().st_size, "sha256": hashlib.sha256(clip.read_bytes()).hexdigest(), "sha256_of": "clip", "seconds": 0, "muted": bool(spec.get("mute")), "cut_from": served,
                           "technical": {"ok": True, "container": info["container"], "codec": info["video"]["codec_name"], "width": info["video"]["width"], "height": info["video"]["height"], "fps": info["video"].get("avg_frame_rate"),
                                         "has_audio": bool(info["audio"]), "low_resolution": info["video"]["height"] < 720, "source_duration_s": round(hit["shots"][-1][0], 1)},
                           "segment": {"in_s": round(hit["start"], 2), "out_s": round(hit["start"] + LENGTH, 2), "duration_s": LENGTH, "after_first_30s": hit["start"] > 30, "chosen_by": "automatic"},
                           "semantic_auto": {"method": "CLIP por frase", "score": hit["value"], "label": max((s for _, _, s in near), key=lambda s: s["positive"])["label"]},
                           "clip": {"file": f"media/{name}.mp4", "bytes": clip.stat().st_size, **av.decode_clip(clip)}, "file": f"media/{name}.mp4", "sheet": f"sheets/{name}.jpg"})
            made.append(name)
        except Exception as error:
            done.append({"video": hit["key"], "ok": False, "why": f"{type(error).__name__}: {error}"[:200]})
    case.state.setdefault("phrase_search", []).append({"moment": spec["moment"], "phrase": spec["phrase"], "videos": done, "made": made})
    shutil.rmtree(base, ignore_errors=True)
    return made


def still(case, video_id: str, at: float) -> str:
    """Un cuadro del clip como imagen. Depende del video: no cuenta como otra fuente."""
    video = next(a for a in case.state["assets"] if a["asset_id"] == video_id)
    number = max([int(a["asset_id"][-2:]) for a in case.state["assets"] if a["modality"] == "image"] or [0]) + 1
    name = f"{case.scene['scene_id']}-i{number:02d}"
    raw, copy = case.tmp / f"{name}.png", case.folder / "media" / f"{name}.jpg"
    r = av.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *av.SAFE, "-ss", f"{at:.3f}", "-i", case.folder / video["file"], "-frames:v", "1", raw], 60)
    if r.returncode or not raw.exists():
        raise ValueError("no se pudo sacar el cuadro")
    asset = {**{k: video.get(k) for k in ("candidate_id", "scene_id", "provider", "found_by", "query", "origin", "state", "identity_in_text", "title", "description", "creator", "date", "source_url", "license_raw", "license_url",
                                          "credit", "restrictions", "media_url", "rights")}, "asset_id": name, "modality": "image", "derived_from": video_id, "seconds": 0, "bytes": 0, "technical": av.image_info(raw, copy),
             "file": f"media/{copy.name}", "frame_at_s": round(video["segment"]["in_s"] + at, 2)}
    asset["sha256"] = hashlib.sha256(copy.read_bytes()).hexdigest()
    raw.unlink()
    case.state["assets"].append(asset)
    return name
