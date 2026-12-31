"""Estrategias A, B, C y E sobre el mismo presupuesto. Nunca lee la carpeta oracle."""
from __future__ import annotations

import hashlib
import json
import re
import time
import unicodedata

from . import adapters, rights


# Añadido después del piloto: el primer módem que eligió la máquina se llamaba «Fake dial-up modem sound».
NOT_AUTHENTIC = re.compile(r"\b(fake|synthesi[sz]ed|re-?creat(ed|ion)|ai[- ]generated|made with (ai|midjourney|dall)|parody|replica sound)\b", re.I)


def norm(text) -> str:
    text = unicodedata.normalize("NFKD", str(text or "").casefold())
    return " ".join(re.findall(r"[^\W_]+", "".join(c for c in text if not unicodedata.combining(c))))


def lexical(scene: dict, cand: dict) -> tuple[bool, float]:
    """La identidad tiene que aparecer en el texto de la fuente. Las palabras de la consulta nunca cuentan como prueba."""
    title, body = f" {norm(cand['title'])} ", f" {norm(cand['title'] + ' ' + cand['description'] + ' ' + cand.get('via_category', ''))} "
    best = 0.0
    for group in scene["match_groups"]:
        terms = [f" {norm(t)} " for t in group]
        if all(t in body for t in terms):
            best = max(best, 1.0 + len(terms) * 0.25 + sum(t in title for t in terms))
    return best > 0, round(best, 3)


def queries(scene: dict, strategy: str, modality: str, config: dict) -> list[tuple[str, str]]:
    if strategy == "C":
        plan = [(q["provider"], q["query"]) for q in scene["search"]["C"][modality]]
    else:
        plan = [(p, scene["search"][strategy][modality]) for p in config["generic_providers"][modality]]
    return plan[:config["max_provider_calls_per_strategy_modality"]]


def _cached(web, provider, query, modality, limit, trusted):
    """Los adaptadores productivos no tienen caché; se guarda su respuesta completa, errores aparte."""
    key = hashlib.sha256(f"{provider}|{query}|{modality}|{limit}".encode()).hexdigest()[:32]
    path = web.cache / f"q2-{key}.json"
    if path.exists():
        web.cache_hits += 1
        return json.loads(path.read_text("utf-8")), True
    for attempt in range(5):
        try:
            rows = adapters.search(web, provider, query, modality, limit, trusted)
            path.write_text(json.dumps(rows, ensure_ascii=False), "utf-8")
            return rows, False
        except Exception as error:
            busy = "too busy" in str(error)          # Commons limita así las búsquedas desde direcciones compartidas
            if attempt == (4 if busy else 2) or not (busy or re.search(r"50\d", str(error))):
                raise
            web.waits = getattr(web, "waits", 0) + 1
            time.sleep((8, 16, 30, 45)[attempt] if busy else 6 * (attempt + 1))


def run_strategy(web, scene, strategy, modality, config, log):
    pools = []
    for provider, query in queries(scene, strategy, modality, config):
        started, entry = time.monotonic(), {"scene_id": scene["scene_id"], "strategy": strategy, "modality": modality, "provider": provider, "query": query, "origin": "automatic"}
        web.raw_hits = None
        family = provider.split("_")[0]
        if web.down.get(family, 0) >= 2:
            entry.update(status="skipped_provider_down", count=0, cached=False, seconds=0)
            log.append(entry)
            pools.append([])
            continue
        try:
            rows, hit = _cached(web, provider, query, modality, config["results_per_call"], config["archive_trusted_collections"])
            web.down[family] = 0
            entry.update(status="ok" if rows else "empty", count=len(rows), cached=hit, raw_hits=web.raw_hits)
        except Exception as error:
            rows = []
            if "red:" in str(error) or type(error).__name__ == "Limited":
                web.down[family] = web.down.get(family, 0) + (2 if type(error).__name__ == "Limited" else 1)      # dos cortes seguidos: ese proveedor se da por caído en este caso
            entry.update(status="error", count=0, cached=False, error=re.sub(r"https?://\S+", "[url]", f"{type(error).__name__}: {error}")[:200])
        entry["seconds"] = round(time.monotonic() - started, 2)
        log.append(entry)
        pools.append([{**r, "query": query, "searched_with": provider, "provider_rank": i} for i, r in enumerate(rows, 1)])
    merged, seen = [], set()
    for i in range(max(map(len, pools), default=0)):
        for pool in pools:
            if i < len(pool):
                r = pool[i]
                key = (r["provider"].replace("archive_audio", "archive").replace("archive_field", "archive").replace("archive_trusted", "archive"), r["provider_asset_id"])
                if key not in seen:
                    seen.add(key)
                    merged.append(r)
    trusted = set(config["archive_trusted_collections"])
    for r in merged:
        r["declared_not_authentic"] = bool(NOT_AUTHENTIC.search(f"{r['title']} {r['description']}"))
        r["identity_in_text"], r["lexical_score"] = lexical(scene, r)
        r["rights"] = rights.assess(r, scene["underlying_ip"] and strategy != "E", bool(trusted & set(r.get("collections") or [])) or "radio-aporee-maps" in (r.get("collections") or []))
    if strategy in ("B", "C"):
        merged.sort(key=lambda r: -r["lexical_score"])
    for i, r in enumerate(merged, 1):
        r.update(scene_id=scene["scene_id"], strategy=strategy, rank=i, candidate_id=f"{r['provider']}:{r['provider_asset_id']}")
    return merged
