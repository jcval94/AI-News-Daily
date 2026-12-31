"""Derechos: la decisión de licencia sigue siendo de pipeline.licenses; aquí solo se normalizan etiquetas y se añade cautela."""
from __future__ import annotations

import re

from pipeline.licenses import assess_license
from pipeline.media_pool import normalized_license

OPENVERSE = {"by": "CC BY", "by-sa": "CC BY-SA", "cc0": "CC0", "pdm": "Public domain", "by-nc": "CC BY-NC",
             "by-nd": "CC BY-ND", "by-nc-sa": "CC BY-NC-SA", "by-nc-nd": "CC BY-NC-ND", "sampling+": "Sampling+"}


def label(provider: str, raw: str) -> str:
    text = str(raw or "").strip()
    if provider == "openverse":
        code, _, version = text.lower().partition(" ")
        if code in OPENVERSE:
            version = version.strip()
            return OPENVERSE[code] + (f" {version}" if version and code not in ("pdm",) else "")
    url = re.match(r"https?://creativecommons\.org/(licenses|publicdomain)/([a-z+-]+)/(\d\.\d)", text.lower())
    if url:
        text = normalized_license(f"https://creativecommons.org/{url[1]}/{url[2]}/{url[3]}/")
    elif re.match(r"(no restrictions|pd-|pd$|copyrighted free use)", text.lower()):
        text = "Public domain" if text.lower().startswith(("pd", "no restrictions")) else text
    return normalized_license(text)


def assess(candidate: dict, underlying_ip: bool, trusted: bool) -> dict:
    """eligible: licencia abierta de una fuente que la revisa. review_required: hay licencia, pero alguien debe confirmarla."""
    name = label(candidate["provider"], candidate.get("license_raw"))
    if candidate["provider"] == "nasa":
        text = f"{candidate.get('title', '')} {candidate.get('description', '')}".lower()
        if re.search(r"copyright|©|courtesy of (?!nasa)|getty|all rights", text):
            return {"license": "NASA, con crédito de terceros", "status": "review_required", "attribution": True, "reason": "La ficha menciona a un tercero"}
        return {"license": "Public domain (NASA)", "status": "eligible", "attribution": True, "reason": "Obra de NASA según sus guías de uso; se pide el crédito"}
    if candidate["provider"] == "peertube":
        return {"license": name or "unknown", "status": "review_required" if name.lower().startswith(("attribution", "public domain")) else "unknown",
                "attribution": True, "reason": "Licencia declarada en un servidor de PeerTube; sin comprobar. Se conserva solo el enlace"}
    verdict = assess_license(candidate["provider"], name)
    status, reason = ("eligible" if verdict["allowed"] else "ineligible"), verdict["reason"]
    if not name or name.lower() == "unknown":
        status, reason = "unknown", "La fuente no declara licencia"
    if status == "eligible" and candidate["provider"].startswith("archive") and not trusted:
        status, reason = "review_required", "Licencia declarada por quien subió el archivo a Internet Archive; sin comprobar"
    if status == "eligible" and underlying_ip:
        status, reason = "review_required", "La licencia cubre la foto o el video, no el personaje o la obra que aparece"
    return {"license": name or "unknown", "status": status, "attribution": verdict["requires_attribution"], "reason": reason}
