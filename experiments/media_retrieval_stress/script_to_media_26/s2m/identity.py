"""Segunda ronda: la cosa exacta o nada.

    python -m experiments.media_retrieval_stress.script_to_media_26.s2m.identity --scenes s02,s09 --out CARPETA_CON_CASOS

Lee input/identity_requests.json. Cada nombre va solo en su consulta, porque Commons exige que aparezcan todas las palabras
y juntar los alias daba cero. Un candidato solo pasa si su ficha trae la identidad completa. No hay sustitutos.
Lo que no se puede bajar queda como enlace, después de comprobar que existe y quién lo publica.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import time
import urllib.parse
from pathlib import Path

from . import av, moment, rights
from .adapters import COMMONS, FILETYPE, PROPS, _archive, _commons_rows, _phrase, openverse
from .run_case import EXT, HERE, Case, check_audio, check_image, check_video, media_url, save
from .search import NOT_AUTHENTIC, norm
from .web import Web

PAGES = ("www.youtube.com", "vimeo.com", "www.yugioh.com", "yugioh.com", "www.rferl.org", "mediaclip.ina.fr", "www.ina.fr", "www.artstation.com", "db.ygoprodeck.com")
KEEP = {"image": 4, "video": 4, "audio": 3}


def named(cand: dict, must: list[list[str]]) -> bool:
    text = f" {norm(' '.join(str(cand.get(k) or '') for k in ('title', 'description', 'date', 'via_category')))} "
    return any(all(f" {norm(t)} " in text or (not norm(t).isascii() and norm(t) in text) for t in group) for group in must)


def judge(case, ask, r, trusted) -> dict:
    """Una licencia abierta sobre un personaje protegido vale si quien la otorga es el dueño de la obra.

    La primera ronda bloqueó por igual los videos que publicó la productora de Mr Bean y las fotos de un muñeco de cera.
    """
    shown = ask.get("evidence", {}).get(f"{r['provider']}:{r.get('provider_asset_id')}")
    if shown:            # la ficha de Archive no declara licencia, pero la página del autor sí la aclara; se guarda dónde se leyó
        return {"license": shown["license"], "status": "eligible", "attribution": True, "reason": shown["reason"], "evidence_url": shown["url"]}
    verdict = rights.assess(r, case.scene["underlying_ip"], bool(trusted & set(r.get("collections") or [])))
    owner = next((o for o in ask.get("rights_holders", []) if norm(o) in norm(r.get("creator"))), None)
    if owner and verdict["status"] == "review_required":
        plain = rights.assess(r, False, False)
        if plain["status"] == "eligible":
            return {**plain, "reason": f"La licencia la otorga el dueño de la obra: {owner}", "granted_by_owner": True}
    return verdict


def commons_phrase(web, name, modality):
    words = re.findall(r"[^\W_]+", name, re.UNICODE)
    data = web.json(COMMONS, generator="search", gsrsearch=f'"{" ".join(words)}" filetype:{FILETYPE[modality]}', gsrnamespace=6, gsrlimit=20, **PROPS)
    return _commons_rows(data, modality, "commons")


def wikidata(web, name):
    """Los archivos y la categoría que Wikidata asocia a la entidad: P18 imagen, P10 video, P51 audio, P373 categoría."""
    api, out = "https://www.wikidata.org/w/api.php", []
    found = web.json(api, action="wbsearchentities", search=name, language="en", uselang="en", limit=5, format="json").get("search", [])
    for hit in found:
        claims = web.json(api, action="wbgetentities", ids=hit["id"], props="claims", format="json")["entities"][hit["id"]].get("claims", {})
        value = lambda p: [c["mainsnak"]["datavalue"]["value"] for c in claims.get(p, []) if c["mainsnak"].get("datavalue")]
        out.append({"id": hit["id"], "label": hit.get("label"), "description": hit.get("description"), "files": value("P18") + value("P10") + value("P51"), "category": (value("P373") or [None])[0]})
    return out


def commons_titles(web, names, modality):
    data = web.json(COMMONS, titles="|".join("File:" + n for n in names[:20]), **PROPS)
    return _commons_rows(data, modality, "commons")


def verify(web, link: dict) -> dict:
    """¿Existe la página y quién la publica? Solo mira la ficha pública; nunca baja el video."""
    url, host = link["url"], urllib.parse.urlsplit(link["url"]).hostname
    out = {**link, "ok": False}
    try:
        if host in ("www.youtube.com", "vimeo.com"):
            base = "https://www.youtube.com/oembed" if host == "www.youtube.com" else "https://vimeo.com/api/oembed.json"
            d = web.json(base, url=url, format="json")
            out.update(ok=True, title=d.get("title"), publisher=d.get("author_name"), publisher_url=d.get("author_url"), duration_s=d.get("duration"))
        elif host == "db.ygoprodeck.com":
            d = web.json(url)["data"][0]
            out.update(ok=True, title=d["name"], publisher="Konami (carta), ficha en YGOPRODeck", url=d.get("ygoprodeck_url") or url, card_id=d["id"])
        else:
            with web._open(url, PAGES, 40) as response:
                page = response.read(400_000).decode("utf-8", "replace")
            title = re.search(r'property="og:title"\s+content="([^"]+)"', page) or re.search(r"<title[^>]*>([^<]+)</title>", page)
            out.update(ok=True, title=html.unescape(title[1]).strip()[:200] if title else "", publisher=host, plays_here=bool(re.search(r"<video|\.m3u8|\.mp4|og:video", page)))
    except Exception as error:
        out["error"] = re.sub(r"https?://\S+", "[url]", f"{type(error).__name__}: {error}")[:160]
    return out


def fetch(case: Case, cand: dict, eyes, ears) -> dict:
    """Baja un candidato. Si la primera ronda ya lo había visto pero no guardó el archivo, lo repone con el mismo nombre."""
    a = case.acquire(cand, eyes, ears)
    if a["state"] != "TECHNICALLY_VALID" or a.get("file") or a.get("_raw"):
        return a
    raw = case.tmp / f"otra-{a['asset_id']}{EXT[a['modality']]}"
    got = case.web.download(media_url(case.web, cand, case.config["max_bytes"][a["modality"]]), raw, case.config["max_bytes"][a["modality"]])
    a.update(sha256=got["sha256"], bytes=got["bytes"])
    if a["modality"] == "image":
        check_image(raw, case.folder, a, case.scene, eyes)
    elif a["modality"] == "audio":
        check_audio(raw, case.folder, a, case.scene, ears, case.config)
    else:
        check_video(raw, case.folder, a, case.scene, eyes, case.config, case.tmp)
        a["_raw"] = str(raw)
        return a
    raw.unlink()
    return a


def run(case: Case, ask: dict, eyes, ears) -> None:
    web, state, trusted = case.web, case.state, set(case.config["archive_trusted_collections"])
    before = state.get("identity_round") or {"queries": [], "candidates": []}      # repetir suma: lo que un proveedor negó hoy no borra lo que dio ayer
    note = {"rule": "identidad completa", "queries": list(before["queries"]), "candidates": [], "links": [], "wikidata": []}
    pool = {m: {} for m in ask["want"]}

    def add(rows, modality, source, query):
        hits = 0
        for r in rows:
            r.setdefault("via_category", "")
            if named(r, ask["must"]) or source == "wikidata":
                hits += 1
                key = f"{r['provider']}:{r['provider_asset_id']}"
                pool[modality].setdefault(key, {**r, "candidate_id": key, "query": query, "strategy": "F", "origin": "automatic", "identity_in_text": True, "searched_with": source,
                                                "declared_not_authentic": bool(NOT_AUTHENTIC.search(r["title"])),
                                                "rights": judge(case, ask, r, trusted)})
        return hits

    def ask_provider(source, query, modality, call):
        entry = {"scene_id": case.scene["scene_id"], "strategy": "F", "provider": source, "query": query, "modality": modality, "origin": "automatic"}
        for attempt in range(5):
            try:
                rows = call()
                entry.update(status="ok" if rows else "empty", count=len(rows), named=add(rows, modality, source, query))
                break
            except Exception as error:
                entry.update(status="error", count=0, error=re.sub(r"https?://\S+", "[url]", str(error))[:160])
                if "too busy" not in str(error):
                    break
                time.sleep((10, 25, 50, 90, 1)[attempt])
        note["queries"].append(entry)

    for name in ask["wikidata"]:
        try:
            note["wikidata"] += wikidata(web, name)
        except Exception as error:
            note["queries"].append({"scene_id": case.scene["scene_id"], "strategy": "F", "provider": "wikidata", "query": name, "status": "error", "error": str(error)[:160]})
    for m in ask["want"]:
        for entity in note["wikidata"]:
            if entity["files"] and named({"title": f"{entity['label']} {entity['description']}", "description": " ".join(map(str, entity["files"]))}, ask["must"]):
                ask_provider("wikidata", entity["id"], m, lambda e=entity: commons_titles(web, e["files"], m))
        for name in ask["names"]:
            ask_provider("commons", name, m, lambda: commons_phrase(web, name, m))
            if m != "video":
                ask_provider("openverse", name, m, lambda: openverse(web, _phrase(name), m, 20))
            if m != "image":
                ask_provider("archive", name, m, lambda: _archive(web, f"title:{_phrase(name)}", m, 20, "archive"))
    for link in ask["links"]:
        note["links"].append(verify(web, link))
    picks = state.setdefault("picks", {})
    for m, found in pool.items():
        ranked = sorted(found.values(), key=lambda c: (c["searched_with"] != "wikidata", c["rights"]["status"] != "eligible", not named({"title": c["title"]}, ask["must"])))
        note["candidates"] += [{k: c.get(k) for k in ("candidate_id", "modality", "title", "description", "creator", "date", "source_url", "width", "height", "duration_s", "rights", "searched_with", "query", "credit")} for c in ranked]
        got = []
        for c in ranked:
            if c["rights"]["status"] == "eligible" and len(got) < KEEP[m] and (m != "video" or 2 <= (c.get("duration_s") or 60) <= 5400):
                try:
                    a = fetch(case, c, eyes, ears)
                except Exception as error:
                    note["queries"].append({"scene_id": case.scene["scene_id"], "strategy": "F", "provider": c["provider"], "query": c["candidate_id"], "modality": m, "status": "error", "error": str(error)[:160]})
                    continue
                if a["state"] == "TECHNICALLY_VALID":
                    got.append(a["asset_id"])
        note["candidates"] += [c for c in before["candidates"] if c["modality"] == m and c["candidate_id"] not in found]
        picks[f"F:{m}"] = list(dict.fromkeys(picks.get(f"F:{m}", []) + got))
    for a in state["assets"]:
        raw = a.pop("_raw", None)
        if raw and Path(raw).exists():
            clip = case.folder / "media" / f"{a['asset_id']}.mp4"
            if not clip.exists():
                av.export_clip(Path(raw), a["segment"]["in_s"], a["segment"]["duration_s"], clip)
                a["clip"] = {"file": f"media/{clip.name}", "bytes": clip.stat().st_size, **av.decode_clip(clip)}
                a["file"] = a["clip"]["file"]
            Path(raw).unlink()
    state["identity_round"] = note
    save(case.path, state)
    if eyes and ask.get("moments"):
        known = {f"{a['candidate_id']}": a for a in state["assets"] if a["modality"] == "video"} | pool.get("video", {})
        for spec in ask["moments"]:
            if any(x["phrase"] == spec["phrase"] and x["made"] for x in state.get("phrase_search", [])):
                continue
            made = moment.run(case, spec, known, eyes)
            picks["F:video"] = made + picks.get("F:video", [])
            if spec.get("stills"):
                picks["F:image"] = [moment.still(case, v, moment.LENGTH / 2) for v in made] + picks.get("F:image", [])
            save(case.path, state)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scenes", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--no-models", action="store_true")
    a = p.parse_args(argv)
    config = json.loads((HERE / "config.json").read_text("utf-8"))
    scenes = {s["scene_id"]: s for s in json.loads((HERE / "input/media_requests.json").read_text("utf-8"))["scenes"]}
    asks = {s["scene_id"]: s for s in json.loads((HERE / "input/identity_requests.json").read_text("utf-8"))["scenes"]}
    eyes = ears = None
    if not a.no_models:
        from .models import Ears, Eyes
        eyes, ears = Eyes(), Ears()
    for sid in a.scenes.split(","):
        case = Case(scenes[sid], config, a.out, Web(a.out / "cache", config["seconds_between_requests"]), False)
        run(case, asks[sid], eyes, ears)
        r = case.state["identity_round"]
        print(sid, {k: v for k, v in case.state["picks"].items() if k[0] == "F"}, len(r["candidates"]), "candidatos,", sum(x["ok"] for x in r["links"]), "enlaces comprobados", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
