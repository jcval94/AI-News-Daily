"""Ejecuta un caso completo: busca con A, B y C, descarga, comprueba, elige con D y completa con E.

    python -m experiments.media_retrieval_stress.script_to_media_26.s2m.run_case --scenes s01,s02 --out /tmp/s2m

Guarda después de cada paso y retoma lo que ya está hecho. Falla si la carpeta oracle está presente (salvo --allow-oracle).
"""
from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

from . import av, rights
from .search import run_strategy
from .web import Web

HERE = Path(__file__).resolve().parents[1]
MODALITIES = ("image", "video", "audio")
EXT = {"image": ".img", "video": ".vid", "audio": ".aud"}


def save(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", "utf-8")
    tmp.replace(path)


def archive_file(web: Web, cand: dict, limit: int) -> str:
    """El mejor archivo público dentro del límite. El adaptador productivo elige el más pequeño, que no sirve para editar."""
    from urllib.parse import quote
    meta = web.json(f"https://archive.org/metadata/{cand['provider_asset_id']}")
    exts = (".mp4", ".ogv", ".webm") if cand["modality"] == "video" else (".flac", ".wav", ".mp3", ".ogg")
    files = [f for f in meta.get("files", []) if not f.get("private") and str(f.get("name", "")).lower().endswith(exts)
             and 0 < int(f.get("size") or 0) <= limit and ".." not in f["name"]]
    if meta.get("is_dark") or not files:
        raise RuntimeError("sin archivo público dentro del límite")
    best = max(files, key=lambda f: int(f["size"]))
    cand["license_raw"] = cand.get("license_raw") or (meta.get("metadata") or {}).get("licenseurl", "")
    return f"https://archive.org/download/{cand['provider_asset_id']}/" + quote(best["name"], safe="/")


def media_url(web: Web, cand: dict, limit: int) -> str:
    provider = cand["provider"]
    if provider.startswith("archive"):
        return archive_file(web, cand, limit)
    if provider == "nasa" and cand["modality"] == "video":
        data = web.json("https://images-api.nasa.gov/asset/" + cand["provider_asset_id"])
        files = [x["href"].replace("http://", "https://").replace(" ", "%20") for x in data["collection"]["items"] if x["href"].lower().endswith(".mp4")]
        for size in ("~medium", "~large", "~mobile", "~orig", "~small"):
            for f in files:
                if size in f:
                    return f
        raise RuntimeError("sin MP4")
    if provider == "commons" and cand["modality"] == "video":
        height, options = cand.get("height") or 0, []
        if (cand.get("bytes") or 1e12) <= limit and height <= 1080:
            return cand["media_url"]
        for d in cand.get("derivatives") or []:
            size = float(d.get("bandwidth") or 0) / 8 * float(cand.get("duration_s") or 0)
            if d["height"] <= 1080 and size <= limit * .9:
                options.append((d["height"], "vp9" in str(d.get("type")), d["src"]))
        if options:
            return max(options)[2]
        raise RuntimeError("ninguna versión cabe en el límite")
    if provider == "commons" and cand["modality"] == "image" and (cand.get("bytes") or 0) > limit:
        raise RuntimeError("la imagen supera el límite")
    if not cand.get("media_url"):
        raise RuntimeError("sin dirección de archivo")
    return cand["media_url"]


def check_image(raw, folder, asset, scene, eyes):
    copy = folder / "media" / f"{asset['asset_id']}.jpg"
    asset["technical"] = av.image_info(raw, copy)
    asset["file"] = f"media/{copy.name}"
    if eyes:
        r = eyes.score([copy], scene["verify"]["clip_positive"], scene["verify"]["clip_negative"])[0]
        asset["semantic_auto"] = {"method": "CLIP", "score": r["positive"], "label": r["label"]}


def check_video(raw, folder, asset, scene, eyes, config, tmp):
    info = av.probe(raw)
    if not info["video"] or info["duration_s"] < 1:
        raise ValueError("no trae imagen en movimiento")
    duration, want = info["duration_s"], config["segment_seconds"]["video"]
    n = min(36, max(8, int(duration / 2)))
    shots = []

    began = time.monotonic()

    def look(times):
        fresh = []
        for t in times:
            if time.monotonic() - began > config["frame_seconds"]:
                break                                   # algunos contenedores viejos buscan muy lento
            p = tmp / f"{asset['asset_id']}-{t:09.2f}.jpg"
            if av.frame(raw, t, p):
                light, spread = av.luma(p)
                fresh.append({"t": round(t, 2), "path": p, "dark": light < 14, "flat": spread < 6})
        if eyes and fresh:
            for f, r in zip(fresh, eyes.score([f["path"] for f in fresh], scene["verify"]["clip_positive"], scene["verify"]["clip_negative"])):
                f.update(score=r["positive"], label=r["label"])
        for f in fresh:
            f.setdefault("score", 0.5)
            f["value"] = 0 if f["dark"] or f["flat"] else f["score"]
        shots.extend(fresh)

    order = sorted(range(n), key=lambda i: (i % 4, i))      # si se acaba el tiempo, lo visto queda repartido
    look([duration * (i + .5) / n for i in order])
    if not shots:
        raise ValueError("no se pudo decodificar ningún fotograma")
    if duration > want * 2:
        center = max(shots, key=lambda f: f["value"])["t"]
        known = {round(f["t"]) for f in shots}
        look([t for t in range(max(0, int(center - want)), min(int(duration), int(center + want)) + 1, 2) if t not in known])
    shots.sort(key=lambda f: f["t"])
    length = min(want, duration)
    starts = sorted({max(0.0, min(f["t"], duration - length)) for f in shots} | {0.0})

    def value(s):
        inside = [f["value"] for f in shots if s - .01 <= f["t"] <= s + length + .01]
        return (sum(inside) / len(inside) if inside else 0) - (0.02 if s < 1 else 0)
    start = max(starts, key=value)
    inside = [f for f in shots if start - .01 <= f["t"] <= start + length + .01] or shots[:1]
    v, a = info["video"], info["audio"]
    asset["technical"] = {"ok": True, "container": info["container"], "codec": v["codec_name"], "width": v["width"], "height": v["height"], "source_duration_s": round(duration, 2),
                          "fps": v.get("avg_frame_rate"), "has_audio": bool(a), "low_resolution": v["height"] < 720}
    asset["segment"] = {"in_s": round(start, 2), "out_s": round(start + length, 2), "duration_s": round(length, 2), "after_first_30s": start > 30, "chosen_by": "automatic"}
    asset["semantic_auto"] = {"method": "CLIP", "score": round(sum(f["value"] for f in inside) / len(inside), 3), "whole_video": round(sum(f["value"] for f in shots) / len(shots), 3),
                              "label": max(inside, key=lambda f: f["value"]).get("label", "")}
    pick = [f for f in shots if f not in inside]
    pick = sorted(pick[::max(1, len(pick) // 7)][:7] + inside[::max(1, len(inside) // 5)][:5], key=lambda f: f["t"])
    av.sheet([(f"{'>> ' if f in inside else ''}{f['t']:.0f}s {f['score']:.2f} {f.get('label', '')}", f["path"]) for f in pick], folder / "sheets" / f"{asset['asset_id']}.jpg")
    asset["sheet"] = f"sheets/{asset['asset_id']}.jpg"
    with av.Image.open(max(inside, key=lambda f: f["value"])["path"]) as im:
        asset["technical"]["dhash"] = av.dhash(im)


def check_audio(raw, folder, asset, scene, ears, config):
    info = av.probe(raw)
    if not info["audio"] or info["duration_s"] < .5:
        raise ValueError("no trae audio útil")
    a, duration, want = info["audio"], info["duration_s"], config["segment_seconds"]["audio"]
    length = min(want, duration)
    windows = []
    if ears:
        count = max(1, min(8, int(duration / (length * .75))))
        began = time.monotonic()
        for i in range(count):
            if time.monotonic() - began > config["frame_seconds"]:
                break
            r = ears.score(raw, (duration - length) * (i / max(1, count - 1)), length, scene["verify"]["clap_positive"], scene["verify"]["clap_negative"], scene["verify"]["audioset_expected"])
            if r:
                r["value"] = round(.5 * r["clap"] + .5 * min(1, r["expected"] / .3), 3)
                windows.append(r)
    best = max(windows, key=lambda w: w["value"]) if windows else {"start": 0.0, "value": .5}
    out = folder / "media" / f"{asset['asset_id']}.mp3"
    av.export_audio(raw, best["start"], length, out)
    level = av.loudness(out)
    asset["technical"] = {"ok": level["decoded"], "container": info["container"], "codec": a["codec_name"], "sample_rate_hz": int(a.get("sample_rate") or 0), "channels": a.get("channels"),
                          "source_duration_s": round(duration, 2), **{k: level[k] for k in ("lufs", "lra", "true_peak_db", "flat_factor", "silence_s")},
                          "silent": level["lufs"] is None or level["lufs"] < -55 or level["silence_s"] > length * .8, "clipped": (level["true_peak_db"] or -99) >= 0 and (level["flat_factor"] or 0) > 10}
    asset["segment"] = {"in_s": round(best["start"], 2), "out_s": round(best["start"] + length, 2), "duration_s": round(length, 2), "after_first_30s": best["start"] > 30, "chosen_by": "automatic"}
    asset["semantic_auto"] = {"method": "CLAP + AST", "score": best["value"], **{k: best.get(k) for k in ("tags", "expected", "clap", "speech", "music")}, "heard_by_human": False}
    asset["file"] = f"media/{out.name}"
    av.spectrogram(out, folder / "sheets" / f"{asset['asset_id']}.png")
    asset["sheet"] = f"sheets/{asset['asset_id']}.png"


def accepted(asset, config) -> bool:
    t, s = asset.get("technical") or {}, asset.get("semantic_auto") or {}
    if asset["state"] != "TECHNICALLY_VALID" or t.get("silent") or asset.get("declared_not_authentic"):
        return False
    if asset["modality"] == "video" and asset["segment"]["duration_s"] < config["min_useful_seconds"]:
        return False
    return s.get("score", 0) >= config["clip_accept" if asset["modality"] != "audio" else "clap_accept"]


class Case:
    def __init__(self, scene, config, out: Path, web: Web, models: bool):
        self.scene, self.config, self.web, self.models = scene, config, web, models
        self.folder = out / scene["scene_id"]
        for d in ("media", "sheets"):
            (self.folder / d).mkdir(parents=True, exist_ok=True)
        self.path = self.folder / "case.json"
        self.state = json.loads(self.path.read_text("utf-8")) if self.path.exists() else {"scene_id": scene["scene_id"], "queries": [], "candidates": {}, "assets": [], "acquisition": []}
        self.tmp = out.parent / (out.name + "-tmp") / scene["scene_id"]
        self.tmp.mkdir(parents=True, exist_ok=True)
        self.deadline, self.keep_raw = time.monotonic() + config["case_seconds"], False
        self.reserved = []         # identificadores que no se pueden reutilizar

    def search(self, strategy):
        for m in MODALITIES:
            key = f"{strategy}:{m}"
            if key not in self.state["candidates"]:
                self.state["candidates"][key] = run_strategy(self.web, self.scene, strategy, m, self.config, self.state["queries"])
                save(self.path, self.state)

    def acquire(self, cand, eyes, ears):
        known = next((a for a in self.state["assets"] if a["candidate_id"] == cand["candidate_id"] and a["modality"] == cand["modality"]), None)
        if known:
            return known
        m = cand["modality"]
        n = max([int(a["asset_id"][-2:]) for a in self.state["assets"] + self.reserved if a["modality"] == m] or [0]) + 1
        asset = {"asset_id": f"{self.scene['scene_id']}-{m[0]}{n:02d}", "candidate_id": cand["candidate_id"], "scene_id": self.scene["scene_id"], "modality": m, "provider": cand["provider"],
                 "found_by": cand["strategy"], "query": cand["query"], "origin": cand.get("origin", "automatic"), "state": "CANDIDATE", "identity_in_text": cand["identity_in_text"],
                 **{k: cand.get(k) for k in ("title", "description", "creator", "date", "source_url", "license_raw", "license_url", "credit", "restrictions", "upstream", "declared_not_authentic")}, "rights": cand["rights"]}
        started, raw = time.monotonic(), self.tmp / f"{cand['modality']}-{len(self.state['assets'])}{EXT[m]}"
        log = {"asset_id": asset["asset_id"], "candidate_id": cand["candidate_id"]}
        try:
            limit = self.config["max_bytes"][m]
            url = media_url(self.web, cand, limit)
            got = self.web.download(url, raw, limit)
            asset.update(media_url=url, bytes=got["bytes"], sha256=got["sha256"], state="DOWNLOADED", retrieved_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
            {"image": lambda: check_image(raw, self.folder, asset, self.scene, eyes), "video": lambda: check_video(raw, self.folder, asset, self.scene, eyes, self.config, self.tmp),
             "audio": lambda: check_audio(raw, self.folder, asset, self.scene, ears, self.config)}[m]()
            asset["state"] = "TECHNICALLY_VALID"
        except Exception as error:
            asset["error"] = re.sub(r"https?://\S+", "[url]", f"{type(error).__name__}: {error}")[:220]
        asset["seconds"] = round(time.monotonic() - started, 2)
        if (m == "video" or self.keep_raw) and asset["state"] == "TECHNICALLY_VALID":
            asset["_raw"] = str(raw)
        else:
            raw.unlink(missing_ok=True)
        self.state["acquisition"].append({**log, "state": asset["state"], "bytes": asset.get("bytes"), "seconds": asset["seconds"], "error": asset.get("error")})
        self.state["assets"].append(asset)
        save(self.path, self.state)
        return asset

    def eligible(self, strategy, m, identity):
        return [c for c in self.state["candidates"].get(f"{strategy}:{m}", []) if c["rights"]["status"] == "eligible" and (c["identity_in_text"] or not identity)
                and (m != "video" or 2 <= (c.get("duration_s") or 60) <= 5400)]

    def dedupe(self, assets):
        out = []
        for a in assets:
            h = (a.get("technical") or {}).get("dhash")
            if any(a["sha256"] == b["sha256"] or (h and (b["technical"].get("dhash")) and av.distance(h, b["technical"]["dhash"]) <= 6) for b in out):
                a["duplicate"] = True
                continue
            out.append(a)
        return out

    def run(self):
        for s in ("A", "B", "C"):
            self.search(s)
        eyes = ears = None
        if self.models:
            from .models import Ears, Eyes
            eyes, ears = Case.eyes, Case.ears = getattr(Case, "eyes", None) or Eyes(), getattr(Case, "ears", None) or Ears()
        picks = self.state.setdefault("picks", {})
        for m in MODALITIES:
            want, top = self.config["accept"][m], self.config["acquire_max_candidates"][m]
            for s, identity in (("A", False), ("B", True), ("C", True)):
                chosen = [self.acquire(c, eyes, ears) for c in self.eligible(s, m, identity)[:want]]
                picks[f"{s}:{m}"] = [a["asset_id"] for a in chosen]
            b, c = self.eligible("B", m, True), self.eligible("C", m, True)
            pool, seen = [], set()
            for i in range(max(len(b), len(c), 0)):
                for group in (c, b):
                    if i < len(group) and group[i]["candidate_id"] not in seen:
                        seen.add(group[i]["candidate_id"])
                        pool.append(group[i])
            for cand in pool[:top]:
                if time.monotonic() < self.deadline:
                    self.acquire(cand, eyes, ears)
            ours = [a for a in self.state["assets"] if a["modality"] == m and a["candidate_id"] in seen and accepted(a, self.config)]
            good = self.dedupe(sorted(ours, key=lambda a: -a["semantic_auto"]["score"]))[:want]
            picks[f"D:{m}"] = [a["asset_id"] for a in good]
            picks[f"E:{m}"] = []
            if len(good) < want:
                key = f"E:{m}"
                if key not in self.state["candidates"]:
                    self.state["candidates"][key] = run_strategy(self.web, self.scene, "E", m, self.config, self.state["queries"])
                extra = []
                for cand in self.eligible("E", m, False):
                    if cand["candidate_id"] in seen or len(extra) >= want - len(good) + 2 or time.monotonic() > self.deadline:
                        continue
                    a = self.acquire(cand, eyes, ears)
                    if a["state"] == "TECHNICALLY_VALID" and not a["technical"].get("silent"):
                        extra.append(a)
                picks[key] = [a["asset_id"] for a in self.dedupe(extra)[:want - len(good)]]
            save(self.path, self.state)
        chosen = {i for k, v in picks.items() if k[0] in "DE" for i in v}
        # El sonido pesa poco: se guardan también los tres mejores, para que la revisión pueda cambiar la elección.
        heard = [a for a in self.state["assets"] if a["modality"] == "audio" and a["state"] == "TECHNICALLY_VALID" and not a["technical"].get("silent")]
        spare = {a["asset_id"] for a in sorted(heard, key=lambda a: -a["semantic_auto"]["score"])[:3]}
        for a in self.state["assets"]:
            raw = a.pop("_raw", None)
            if raw and Path(raw).exists():
                if a["asset_id"] in chosen:
                    clip = self.folder / "media" / f"{a['asset_id']}.mp4"
                    try:
                        av.export_clip(Path(raw), a["segment"]["in_s"], a["segment"]["duration_s"], clip)
                        a["clip"] = {"file": f"media/{clip.name}", "bytes": clip.stat().st_size, **av.decode_clip(clip)}
                        a["file"] = a["clip"]["file"]
                    except Exception as error:
                        a["clip"] = {"error": str(error)[:200]}
                Path(raw).unlink()
            if a["modality"] == "audio" and a["asset_id"] in spare:
                continue
            if a["modality"] != "video" and a["asset_id"] not in chosen and a.get("file"):
                keep = self.folder / a["file"]
                if a["modality"] == "image" and keep.exists():
                    thumb = self.folder / "sheets" / f"{a['asset_id']}.jpg"
                    with av.Image.open(keep) as im:
                        im.thumbnail((420, 420))
                        im.save(thumb, "JPEG", quality=70)
                    a["sheet"] = f"sheets/{thumb.name}"
                keep.unlink(missing_ok=True)
                a.pop("file")
        self.state["cost"] = {"usd": 0, "paid_calls": 0, "http_requests": self.web.requests, "cache_hits": self.web.cache_hits, "provider_waits": getattr(self.web, "waits", 0), "downloaded_bytes": sum(a.get("bytes") or 0 for a in self.state["assets"])}
        self.state["done"] = True
        save(self.path, self.state)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scenes", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--no-models", action="store_true")
    p.add_argument("--allow-oracle", action="store_true")
    a = p.parse_args(argv)
    if (HERE / "oracle").exists() and not a.allow_oracle:
        raise SystemExit("La carpeta oracle está presente. Quítala antes de buscar: el buscador no puede ver las respuestas.")
    config = json.loads((HERE / "config.json").read_text("utf-8"))
    scenes = {s["scene_id"]: s for s in json.loads((HERE / "input/media_requests.json").read_text("utf-8"))["scenes"]}
    failed = []
    for sid in a.scenes.split(","):
        web = Web(a.out / "cache", config["seconds_between_requests"])
        case = Case(scenes[sid], config, a.out, web, not a.no_models)
        if case.state.get("done"):
            print(f"{sid}: ya estaba completo")
            continue
        started = time.monotonic()
        try:
            case.run()
            print(f"{sid}: {({k: len(v) for k, v in case.state['picks'].items()})} en {time.monotonic() - started:.0f} s", flush=True)
        except Exception as error:
            failed.append(sid)
            print(f"::error::{sid}: {type(error).__name__}: {error}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
