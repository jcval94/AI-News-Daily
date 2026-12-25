"""Alternativas originales, deterministas y sin modelos para casos donde la obra es ajena o no hay registro posible.

    python -m experiments.media_retrieval_stress.script_to_media_26.generated.make --out CARPETA [--sheet]

Son ilustraciones y sonidos recreados. Nunca cuentan como material recuperado ni como evidencia.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import wave
from pathlib import Path

import cairocffi as cairo
import numpy as np

W, H, FPS, RATE = 1920, 1080, 30, 44100
INK, AMBER, PAPER, GREY = (0.055, 0.055, 0.06), (1.0, 0.69, 0.13), (0.96, 0.94, 0.9), (0.35, 0.35, 0.38)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()


def background(c):
    c.set_source_rgb(*INK)
    c.paint()


def text(c, s, x, y, size, color=PAPER, bold=False, center=True):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    w = c.text_extents(s)[2]
    c.move_to(x - w / 2 if center else x, y)
    c.set_source_rgb(*color)
    c.show_text(s)


def card(c, x, y, angle, mark, glow=0.0, scale=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(scale, scale)
    if glow:
        c.set_source_rgba(*AMBER, .25 * glow)
        rounded(c, -205, -285, 410, 570, 46)
        c.fill()
    c.set_source_rgb(*PAPER)
    rounded(c, -180, -260, 360, 520, 24)
    c.fill()
    c.set_source_rgb(*INK)
    c.set_line_width(6)
    rounded(c, -156, -236, 312, 472, 14)
    c.stroke()
    c.set_source_rgb(*AMBER)
    if mark in ("circle", "both"):
        c.arc(0, 0, 70, 0, math.tau)
        c.fill()
    if mark in ("wings", "both"):
        reach = 125 if mark == "both" else 110
        for s in (-1, 1):
            c.move_to(s * (62 if mark == "both" else 8), 8)
            c.curve_to(s * 80, -70, s * reach, -92, s * (reach + 12), -120)
            c.curve_to(s * reach, -10, s * 90, 46, s * (52 if mark == "both" else 8), 44)
            c.close_path()
            c.fill()
    c.restore()


def fusion(c, t):
    """Dos cartas en blanco se vuelven una. Sin personaje ni nombre."""
    background(c)
    join, flash = ease((t - 1.6) / 1.5), max(0, 1 - abs(t - 3.2) / .45)
    gap = 430 * (1 - join)
    if t < 3.2:
        card(c, W / 2 - gap, H / 2 + 12 * math.sin(t * 2), -.09 * (1 - join), "circle")
        card(c, W / 2 + gap, H / 2 - 12 * math.sin(t * 2), .09 * (1 - join), "wings")
    else:
        k = ease((t - 3.2) / .6)
        card(c, W / 2, H / 2, 0, "both", glow=k, scale=1 + .22 * k)
    if flash:
        c.set_source_rgba(1, .93, .75, flash * .9)
        c.arc(W / 2, H / 2, 200 + 900 * (1 - flash), 0, math.tau)
        c.fill()


STOP = 5.4


def wheel_angle(t):
    x = min(t, STOP) / STOP
    return 27.3 * (1 - (1 - x) ** 3)


def roulette(c, t):
    """Una rueda que frena y puede caer bien o mal."""
    background(c)
    n, cx, cy, r, a = 12, W / 2, H / 2 + 30, 400, wheel_angle(t)
    for i in range(n):
        c.move_to(cx, cy)
        c.arc(cx, cy, r, a + math.tau * i / n, a + math.tau * (i + 1) / n)
        c.close_path()
        c.set_source_rgb(*(AMBER if i % 4 == 0 else GREY if i % 2 else (.16, .16, .18)))
        c.fill()
    c.set_source_rgb(*PAPER)
    c.set_line_width(12)
    c.arc(cx, cy, r, 0, math.tau)
    c.stroke()
    for i in range(n):
        b = a + math.tau * i / n
        c.arc(cx + r * math.cos(b), cy + r * math.sin(b), 13, 0, math.tau)
        c.fill()
    c.set_source_rgb(*INK)
    c.arc(cx, cy, 80, 0, math.tau)
    c.fill()
    c.set_source_rgb(*PAPER)
    c.arc(cx, cy, 30, 0, math.tau)
    c.fill()
    phase = (a / (math.tau / n)) % 1
    kick = .28 * max(0, 1 - phase * 5) if t < STOP else 0
    c.save()
    c.translate(cx, cy - r - 62)
    c.rotate(kick)
    c.move_to(-26, -30)
    c.line_to(26, -30)
    c.line_to(0, 62)
    c.close_path()
    c.fill()
    c.restore()


def pool(c, t):
    """El fondo de una alberca: azulejo, luz y una junta que se acerca."""
    zoom = 1 + .55 * ease(t / 7)
    c.set_source_rgb(.02, .33, .52)
    c.paint()
    c.save()
    c.translate(W / 2, H / 2)
    c.scale(zoom, zoom)
    size = 120
    for ix in range(-9, 10):
        for iy in range(-6, 7):
            x, y = ix * size, iy * size
            wob = 5 * math.sin(t * 1.6 + ix * .9 + iy * .6)
            shade = .5 + .5 * math.sin(ix * 12.9898 + iy * 78.233)
            light = .5 + .5 * math.sin(ix * .8 + t * 1.2 + math.sin(iy * .9 - t))
            c.set_source_rgb(.03 + .05 * light, .42 + .06 * shade + .16 * light, .62 + .05 * shade + .16 * light)
            rounded(c, x - size / 2 + 4 + wob, y - size / 2 + 4 + wob * .6, size - 8, size - 8, 6)
            c.fill()
    c.set_line_width(7)
    for k in range(15):
        c.set_source_rgba(.85, .98, 1, .13 + .05 * math.sin(k + t))
        for q in range(133):
            s = q / 4
            x = -1060 + s * 68
            y = -620 + k * 88 + 34 * math.sin(s * .55 + t * 1.5 + k * 1.7) + 20 * math.sin(s * 1.1 - t * 1.1 + k)
            (c.move_to if q == 0 else c.line_to)(x, y)
        c.stroke()
    c.restore()


RNG = np.random.default_rng(1986)
BUBBLES = [(float(a), float(b), float(d)) for a, b, d in zip(RNG.uniform(-1, 1, 260), RNG.uniform(0, 1, 260), RNG.uniform(.5, 1, 260))]


def lake(c, t):
    """Corte del lago: el gas está abajo, algo lo remueve, sube y se derrama hacia el valle."""
    background(c)
    top, floor = 430, 930
    c.set_source_rgb(.2, .17, .14)
    c.move_to(0, 1080)
    c.line_to(0, 330)
    c.curve_to(200, 360, 300, 400, 380, top - 14)
    c.curve_to(460, 720, 560, floor, 760, floor)
    c.curve_to(960, floor, 1060, 720, 1140, top - 14)
    c.curve_to(1300, 520, 1500, 800, 1920, 880)
    c.line_to(1920, 1080)
    c.close_path()
    c.fill()
    c.save()
    c.move_to(384, top)
    c.curve_to(462, 720, 560, floor, 760, floor)
    c.curve_to(960, floor, 1058, 720, 1136, top)
    c.close_path()
    c.clip()
    g = cairo.LinearGradient(0, top, 0, floor)
    g.add_color_stop_rgb(0, .10, .38, .50)
    g.add_color_stop_rgb(1, .03, .12, .19)
    c.set_source(g)
    c.paint()
    for i, (bx, by, d) in enumerate(BUBBLES):
        rise = ease((t - 2.2 - .9 * (1 - by) * d) / 1.7)
        x, y = 760 + bx * (300 - 120 * by) * (1 - .45 * rise), 760 + by * 160
        y -= (y - top) * rise
        x += 14 * math.sin(t * 4 + i) * (rise if rise < 1 else 0)
        if rise < 1:
            c.set_source_rgba(1, .8, .4, .95)
            c.arc(x, y, 4 + 7 * rise * d, 0, math.tau)
            c.fill()
    c.restore()
    out = ease((t - 3.6) / 3.0)
    for i in range(150):
        bx, by, d = BUBBLES[i]
        k = out * 1.25 - i / 150 * .5
        if k <= 0:
            continue
        k = min(1, k)
        x = 760 + (i % 9 - 4) * 40 + k * (330 + 800 * by)
        ground = top - 14 if x < 1140 else 416 + (x - 1140) * .62 if x < 1700 else 763 + (x - 1700) * .53
        lift = 130 * math.sin(math.pi * min(1, k * 1.6)) if k < .62 else 0
        c.set_source_rgba(1, .8, .45, .10 * (1 - .3 * k))
        c.arc(x, ground - 40 - lift - 26 * bx, 74 + 30 * d, 0, math.tau)
        c.fill()
    if t < 2.4:
        text(c, "gas disuelto en el fondo", 760, 1015, 52, AMBER)
    elif t > 4.6:
        text(c, "pesa más que el aire: baja al valle", 1300, 150, 52, AMBER)


CLIPS = {"s01-gv01": ("s01", fusion, 6.0, "Dos cartas en blanco que se unen", "Ilustración original. No muestra la carta ni al personaje."),
         "s09-gv01": ("s09", roulette, 7.0, "Rueda que frena", "Ilustración original con sonido sintetizado."),
         "s11-gv01": ("s11", pool, 7.0, "Fondo de una alberca", "Ilustración original. No reproduce el episodio."),
         "s20-gv01": ("s20", lake, 7.5, "Cómo sale el gas del lago", "Esquema simplificado, sin escala. No es una reconstrucción medida.")}


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((x * 32767).astype("<i2").tobytes())


def wheel_sound(seconds=7.0):
    """Un golpe por cada tope que pasa, con el mismo movimiento de la rueda dibujada."""
    x, rng = np.zeros(int(seconds * RATE)), np.random.default_rng(9)
    ts = np.linspace(0, seconds, int(seconds * 2000))
    steps = np.floor(np.array([wheel_angle(t) for t in ts]) / (math.tau / 12)).astype(int)
    for i in np.flatnonzero(np.diff(steps)):
        start, n = int(ts[i] * RATE), int(.05 * RATE)
        e = np.exp(-np.arange(n) / (.006 * RATE))
        hit = (rng.normal(0, .5, n) + np.sin(math.tau * 1900 * np.arange(n) / RATE)) * e * .28
        x[start:start + n] += hit[:len(x) - start]
    return x


def modem_sound():
    """Recreación simplificada de una llamada: tono, marcado, respuesta con saltos de fase, negociación y datos. No es una grabación."""
    rng, parts = np.random.default_rng(56000), []
    tone = lambda fs, d, a=.22: sum(a * np.sin(math.tau * f * np.arange(int(d * RATE)) / RATE) for f in fs)
    gap = lambda d: np.zeros(int(d * RATE))
    parts += [tone((350, 440), .9, .16), gap(.05)]
    rows, cols = {"1": 697, "2": 697, "3": 697, "4": 770, "5": 770, "6": 770, "7": 852, "8": 852, "9": 852, "0": 941}, {"1": 1209, "4": 1209, "7": 1209, "2": 1336, "5": 1336, "8": 1336, "0": 1336, "3": 1477, "6": 1477, "9": 1477}
    for d in "5550142":
        parts += [tone((rows[d], cols[d]), .09, .2), gap(.06)]
    parts += [gap(.5)]
    n = np.arange(int(2.4 * RATE)) / RATE
    parts += [.26 * np.sin(math.tau * 2100 * n + math.pi * np.floor(n / .45)) * (1 + .2 * np.sin(math.tau * 15 * n)), gap(.08)]

    def scrambled(seconds, baud, carrier, amp):
        k = rng.integers(0, 4, int(seconds * baud) + 2)
        i = (np.arange(int(seconds * RATE)) / RATE * baud).astype(int)
        t = np.arange(int(seconds * RATE)) / RATE
        return amp * np.sin(math.tau * carrier * t + k[i] * math.pi / 2)
    parts += [scrambled(.9, 300, 1080, .2) + scrambled(.9, 300, 1750, .14), gap(.07), tone((600, 1200, 2250, 3000), .5, .08), tone((1800,), .12, .2),
              scrambled(1.1, 600, 1800, .2) + scrambled(1.1, 600, 1200, .1), gap(.05)]
    m = int(3.6 * RATE)
    spec = np.fft.rfft(rng.normal(0, 1, m))
    f = np.fft.rfftfreq(m, 1 / RATE)
    spec *= (1 / (1 + (300 / np.maximum(f, 1)) ** 6)) * (1 / (1 + (f / 3500) ** 14))
    noise = np.fft.irfft(spec, m)
    noise *= .17 / noise.std() * np.interp(np.arange(m), [0, m * .05, m * .22, m * .24, m], [.4, 1, 1, .72, .8])
    x = np.concatenate([*parts, noise])
    k = int(.08 * RATE)
    x[-k:] *= np.linspace(1, 0, k)
    return x * .9


def render(draw, seconds, out: Path, audio: Path | None):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    args += ["-i", str(audio), "-c:a", "aac", "-b:a", "128k", "-shortest"] if audio else []
    p = subprocess.Popen([*args, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surface)
    for i in range(int(seconds * FPS)):
        draw(c, i / FPS)
        surface.flush()
        p.stdin.write(bytes(surface.get_data()))
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"no se pudo escribir {out.name}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--sheet", action="store_true", help="solo una hoja con fotogramas de cada clip")
    a = p.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    if a.sheet:
        cell = (480, 270)
        sheet = cairo.ImageSurface(cairo.FORMAT_RGB24, cell[0] * 5, cell[1] * len(CLIPS))
        c = cairo.Context(sheet)
        for r, (_, draw, seconds, *_rest) in enumerate(CLIPS.values()):
            for k in range(5):
                s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
                draw(cairo.Context(s), seconds * (k + .5) / 5)
                c.save()
                c.translate(k * cell[0], r * cell[1])
                c.scale(cell[0] / W, cell[1] / H)
                c.set_source_surface(s)
                c.paint()
                c.restore()
        sheet.write_to_png(str(a.out / "sheet.png"))
        return 0
    write_wav(a.out / "wheel.wav", wheel_sound())
    write_wav(a.out / "modem.wav", modem_sound())
    assets = []

    def add(ident, scene, modality, file, title, note, method):
        path = a.out / file
        assets.append({"asset_id": ident, "scene_id": scene, "modality": modality, "file": file, "title": title, "note": note, "method": method, "license": "Original del laboratorio",
                       "kind": "generated", "counts_as_recovered": False, "bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    for ident, (scene, draw, seconds, title, note) in CLIPS.items():
        render(draw, seconds, a.out / f"{ident}.mp4", a.out / "wheel.wav" if scene == "s09" else None)
        add(ident, scene, "video", f"{ident}.mp4", title, note, "cairo + FFmpeg")
    for ident, scene, wav, title, note in (("s09-ga01", "s09", "wheel.wav", "Rueda con topes que frena", "Efecto sintetizado."),
                                           ("s15-ga01", "s15", "modem.wav", "Módem recreado", "Recreación sintetizada y simplificada. No es una grabación ni un protocolo V.90 real.")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a.out / wav), "-c:a", "libmp3lame", "-b:a", "192k", str(a.out / f"{ident}.mp3")], check=True)
        add(ident, scene, "audio", f"{ident}.mp3", title, note, "síntesis con NumPy")
    for f in ("wheel.wav", "modem.wav"):
        (a.out / f).unlink()
    (a.out / "manifest.json").write_text(json.dumps({"schema_version": 1, "assets": assets}, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"{len(assets)} recursos originales")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
