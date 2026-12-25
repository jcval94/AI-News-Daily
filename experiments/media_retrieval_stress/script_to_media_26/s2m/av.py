"""Comprobación física de imagen, video y audio con Pillow y FFmpeg. Sin red ni modelos."""
from __future__ import annotations

import json
import math
import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

Image.MAX_IMAGE_PIXELS = 400_000_000
SAFE = ["-protocol_whitelist", "file"]


def run(args, timeout=300):
    return subprocess.run([str(a) for a in args], capture_output=True, text=True, timeout=timeout, errors="replace")


def probe(path: Path) -> dict:
    r = run(["ffprobe", "-v", "error", *SAFE, "-show_entries", "format=duration,format_name,bit_rate:stream=codec_type,codec_name,width,height,avg_frame_rate,sample_rate,channels,duration:stream_disposition=attached_pic",
             "-of", "json", path], 60)
    if r.returncode:
        raise ValueError("ffprobe no pudo abrirlo")
    data = json.loads(r.stdout)
    streams = data.get("streams", [])
    v = next((s for s in streams if s["codec_type"] == "video" and not (s.get("disposition") or {}).get("attached_pic") and s.get("codec_name") not in ("mjpeg", "png", "gif")), None)
    a = next((s for s in streams if s["codec_type"] == "audio"), None)
    duration = float((data.get("format") or {}).get("duration") or (v or a or {}).get("duration") or 0)
    return {"container": data["format"].get("format_name"), "duration_s": round(duration, 3), "video": v, "audio": a}


def dhash(image: Image.Image) -> str:
    g = image.convert("L").resize((9, 8), Image.LANCZOS)
    px = g.tobytes()
    return f"{sum((px[r * 9 + c] > px[r * 9 + c + 1]) << (r * 8 + c) for r in range(8) for c in range(8)):016x}"


def distance(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def image_info(path: Path, web_copy: Path) -> dict:
    with Image.open(path) as im:
        fmt, size = im.format, im.size
        im.draft("RGB", (3200, 3200))
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA", "P"):
            rgba = im.convert("RGBA")
            im = Image.new("RGB", rgba.size, "white")
            im.paste(rgba, mask=rgba.split()[-1])
        im = im.convert("RGB")
        im.load()
        digest = dhash(im)
        im.thumbnail((2400, 2400), Image.LANCZOS)
        im.save(web_copy, "JPEG", quality=88)
    return {"ok": True, "format": fmt, "width": size[0], "height": size[1], "megapixels": round(size[0] * size[1] / 1e6, 2), "dhash": digest,
            "low_resolution": min(size) < 720}


def frame(path: Path, t: float, out: Path, width=336) -> bool:
    try:
        r = _frame(path, t, out, width)
    except subprocess.TimeoutExpired:
        return False
    return r.returncode == 0 and out.exists() and out.stat().st_size > 0


def _frame(path, t, out, width):
    return run(["ffmpeg", "-v", "error", "-y", *SAFE, "-ss", f"{max(0, t):.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3", out], 45)


def luma(path: Path) -> tuple[float, float]:
    with Image.open(path) as im:
        px = im.convert("L").resize((32, 18)).tobytes()
    mean = sum(px) / len(px)
    return mean, math.sqrt(sum((p - mean) ** 2 for p in px) / len(px))


def decode_clip(path: Path) -> dict:
    """Decodifica el clip completo y busca negro y congelación."""
    r = run(["ffmpeg", "-v", "info", "-nostdin", *SAFE, "-i", path, "-map", "0:v:0", "-vf", "blackdetect=d=0.5:pix_th=0.10,freezedetect=n=-60dB:d=2", "-f", "null", "-"], 300)
    black = sum(float(x) for x in re.findall(r"black_duration:([\d.]+)", r.stderr))
    freeze = sum(float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", r.stderr))
    if "freeze_start" in r.stderr and not freeze:
        freeze = -1.0
    return {"decoded": r.returncode == 0, "black_s": round(black, 2), "frozen_s": round(freeze, 2)}


def export_clip(src: Path, start: float, length: float, out: Path, height=1080) -> None:
    r = run(["ffmpeg", "-v", "error", "-y", *SAFE, "-ss", f"{start:.3f}", "-i", src, "-t", f"{length:.3f}", "-map", "0:v:0", "-map", "0:a:0?",
             "-vf", f"scale=-2:'min({height},ih)',format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "6M", "-bufsize", "12M",
             "-c:a", "aac", "-b:a", "128k", "-ac", "2", "-movflags", "+faststart", "-map_metadata", "-1", out], 600)
    if r.returncode:
        raise ValueError("no se pudo exportar el clip: " + r.stderr[-160:])


def loudness(path: Path) -> dict:
    r = run(["ffmpeg", "-nostdin", *SAFE, "-i", path, "-map", "0:a:0", "-af", "ebur128=peak=true,astats=metadata=0:reset=0,silencedetect=n=-50dB:d=0.7", "-f", "null", "-"], 300)
    text = r.stderr
    tail = text[text.rfind("Summary:"):] if "Summary:" in text else ""

    def number(pattern, source):
        m = re.search(pattern, source)
        try:
            return round(float(m[1]), 2) if m else None
        except ValueError:
            return None
    silence = sum(float(x) for x in re.findall(r"silence_duration: ([\d.]+)", text))
    return {"decoded": r.returncode == 0, "lufs": number(r"I:\s+(-?[\d.]+|-inf) LUFS", tail), "lra": number(r"LRA:\s+(-?[\d.]+) LU", tail),
            "true_peak_db": number(r"Peak:\s+(-?[\d.]+|-inf) dBFS", tail), "flat_factor": number(r"Overall[\s\S]*?Flat factor: ([\d.]+)", text), "silence_s": round(silence, 2)}


def export_audio(src: Path, start: float, length: float, out: Path) -> None:
    fade = min(0.25, length / 8)
    r = run(["ffmpeg", "-v", "error", "-y", *SAFE, "-ss", f"{start:.3f}", "-i", src, "-t", f"{length:.3f}", "-map", "0:a:0", "-vn",
             "-af", f"afade=t=in:d=0.03,afade=t=out:st={max(0, length - fade):.3f}:d={fade:.3f}", "-c:a", "libmp3lame", "-b:a", "192k", "-map_metadata", "-1", out], 300)
    if r.returncode:
        raise ValueError("no se pudo exportar el audio: " + r.stderr[-160:])


def spectrogram(src: Path, out: Path) -> None:
    run(["ffmpeg", "-v", "error", "-y", *SAFE, "-i", src, "-lavfi", "aformat=channel_layouts=mono,showspectrumpic=s=900x260:legend=1:scale=log:fscale=lin", "-frames:v", "1", out], 180)


def sheet(frames: list[tuple[str, Path]], out: Path, columns=4, width=300) -> None:
    """Hoja de contactos para revisar muchos fotogramas de una vez."""
    cells = []
    for text, path in frames:
        with Image.open(path) as im:
            im = im.convert("RGB")
            im.thumbnail((width, width))
            cell = Image.new("RGB", (width, 190), "#141414")
            im.thumbnail((width, 168))
            cell.paste(im, ((width - im.width) // 2, 0))
            ImageDraw.Draw(cell).text((4, 173), text[:52], fill="#ffd27a")
            cells.append(cell)
    if not cells:
        return
    rows = math.ceil(len(cells) / columns)
    canvas = Image.new("RGB", (columns * width, rows * 190), "#141414")
    for i, cell in enumerate(cells):
        canvas.paste(cell, ((i % columns) * width, (i // columns) * 190))
    canvas.save(out, "JPEG", quality=72)
