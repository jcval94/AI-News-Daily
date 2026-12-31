"""Un formato común para los adaptadores que ya existen, más los que faltaban: audio, categorías de Commons e imágenes de NASA."""
from __future__ import annotations

import html
import re
from types import SimpleNamespace

TAGS = re.compile(r"<[^>]*>")
EXT = {"image": (".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"), "video": (".webm", ".ogv", ".mp4", ".mpg", ".mpeg", ".mov"),
       "audio": (".ogg", ".oga", ".opus", ".mp3", ".wav", ".flac")}
COMMONS = "https://commons.wikimedia.org/w/api.php"


def clean(value, limit=700) -> str:
    if isinstance(value, (list, tuple)):
        value = "; ".join(str(v) for v in value)
    return " ".join(html.unescape(TAGS.sub(" ", str(value or ""))).split())[:limit]


def row(provider, ident, modality, page, **extra) -> dict:
    base = {"provider": provider, "provider_asset_id": str(ident), "modality": modality, "source_url": page, "title": "", "description": "",
            "creator": "", "license_raw": "", "date": "", "width": None, "height": None, "duration_s": None, "media_url": None, "bytes": None}
    return {**base, **extra}


def _commons_rows(data, modality, provider):
    rows = []
    for page in (data.get("query") or {}).get("pages", []):
        info = (page.get("videoinfo") or page.get("imageinfo") or [{}])[0]
        name = page.get("title", "")
        mime = str(info.get("mime", ""))
        kind = ("audio" if mime.startswith("audio/") or name.lower().endswith((".oga", ".opus", ".wav", ".flac", ".mp3")) else
                "video" if mime.startswith("video/") else "image" if mime.startswith("image/") else "")
        if mime == "application/ogg":
            kind = "video" if info.get("height") else "audio"
        if kind != modality or mime in ("image/svg+xml", "image/gif", "image/vnd.djvu", "image/x-xcf") or not info.get("url"):
            continue
        ext = {k: v.get("value", "") for k, v in (info.get("extmetadata") or {}).items()}
        rows.append((page.get("index", 9999), row(
            provider, page["pageid"], modality, info.get("descriptionurl", ""), title=clean(name.removeprefix("File:"), 240),
            description=clean(str(ext.get("ImageDescription", "")) + " | " + str(ext.get("Categories", "")), 900), creator=clean(ext.get("Artist"), 240),
            license_raw=clean(ext.get("LicenseShortName"), 80), license_url=clean(ext.get("LicenseUrl"), 200),
            date=clean(ext.get("DateTimeOriginal"), 80), credit=clean(ext.get("Credit"), 240), restrictions=clean(ext.get("Restrictions"), 160),
            width=info.get("width") or None, height=info.get("height") or None, duration_s=info.get("duration"), media_url=info["url"],
            bytes=info.get("size"), file_title=name,
            derivatives=[{k: d.get(k) for k in ("src", "height", "bandwidth", "type")} for d in info.get("derivatives", [])
                         if str(d.get("type", "")).startswith("video/") and d.get("height")])))
    return [r for _, r in sorted(rows, key=lambda x: x[0])]


PROPS = dict(action="query", format="json", formatversion=2, prop="videoinfo", viprop="url|size|mime|extmetadata|derivatives", viextmetadatalanguage="en")
FILETYPE = {"image": "bitmap", "video": "video", "audio": "audio"}


def commons(web, query, modality, limit):
    """Misma consulta que el adaptador productivo (todas las palabras, entre comillas), con dimensiones y para las tres modalidades."""
    words = re.findall(r"[^\W_]+", query, re.UNICODE)
    data = web.json(COMMONS, generator="search", gsrsearch=" ".join(f'"{w}"' for w in words) + f" filetype:{FILETYPE[modality]}",
                    gsrnamespace=6, gsrlimit=limit, **PROPS)
    web.raw_hits = len((data.get("query") or {}).get("pages", []))
    return _commons_rows(data, modality, "commons")


def commons_category(web, query, modality, limit):
    """Busca una categoría por nombre, toma la primera coincidencia y lista sus archivos de la modalidad pedida."""
    found = web.json(COMMONS, action="query", format="json", formatversion=2, list="search", srsearch=f'intitle:"{query}"', srnamespace=14, srlimit=5)
    titles = [x["title"] for x in (found.get("query") or {}).get("search", [])]
    exact = [t for t in titles if t.removeprefix("Category:").lower() == query.lower()]
    if not titles:
        return []
    category = (exact or titles)[0]
    data = web.json(COMMONS, generator="search", gsrsearch=f'incategory:"{category.removeprefix("Category:")}" filetype:{FILETYPE[modality]}',
                    gsrnamespace=6, gsrlimit=limit, **PROPS)
    rows = _commons_rows(data, modality, "commons")
    if not rows:
        data = web.json(COMMONS, generator="search", gsrsearch=f'deepcategory:"{category.removeprefix("Category:")}" filetype:{FILETYPE[modality]}',
                        gsrnamespace=6, gsrlimit=limit, **PROPS)
        rows = _commons_rows(data, modality, "commons")
    return [{**r, "via_category": category} for r in rows]


def openverse(web, query, modality, limit):
    """Imagen y audio. El audio incluye Freesound a través de la API pública de Openverse, sin clave."""
    if modality == "video":
        return []
    data = web.json(f"https://api.openverse.org/v1/{'images' if modality == 'image' else 'audio'}/", q=query, page_size=min(20, limit))
    rows = []
    for x in data.get("results", []):
        rows.append(row("openverse", x["id"], modality, x.get("foreign_landing_url") or x.get("url"), title=clean(x.get("title"), 240),
                        description=clean(" ".join(t.get("name", "") for t in x.get("tags") or []), 500), creator=clean(x.get("creator"), 160),
                        license_raw=f"{x.get('license', '')} {x.get('license_version') or ''}".strip(), license_url=x.get("license_url") or "",
                        width=x.get("width"), height=x.get("height"), duration_s=(x.get("duration") or 0) / 1000 or None,
                        media_url=x.get("url"), bytes=x.get("filesize"), upstream=x.get("source")))
    return rows


def _archive(web, clause, modality, limit, provider):
    kind = "movies" if modality == "video" else "audio"
    data = web.json("https://archive.org/advancedsearch.php", q=f"mediatype:{kind} AND NOT access-restricted-item:true AND {clause}",
                    rows=limit, output="json", **{"fl[]": ["identifier", "title", "description", "creator", "licenseurl", "rights", "collection", "date"], "sort[]": "downloads desc"})
    rows = []
    for x in (data.get("response") or {}).get("docs", []):
        collections = x.get("collection") if isinstance(x.get("collection"), list) else [x.get("collection") or ""]
        rows.append(row(provider, x["identifier"], modality, f"https://archive.org/details/{x['identifier']}", title=clean(x.get("title"), 240),
                        description=clean(x.get("description")), creator=clean(x.get("creator"), 160), license_raw=clean(x.get("licenseurl") or x.get("rights"), 200),
                        date=clean(x.get("date"), 40), collections=collections))
    return rows


def _phrase(query):
    return '"' + " ".join(re.findall(r"[^\W_]+", query, re.UNICODE)) + '"'


def archive_audio(web, query, modality, limit):
    return _archive(web, f"title:{_phrase(query)}", "audio", limit, "archive_audio")


def archive_field(web, query, modality, limit):
    """Grabaciones de campo geolocalizadas de radio aporee, alojadas en Internet Archive."""
    return _archive(web, f"collection:radio-aporee-maps AND ({_phrase(query)})", "audio", limit, "archive_field")


def archive_trusted(web, query, modality, limit, collections=()):
    clause = " OR ".join(f"collection:{c}" for c in collections)
    return _archive(web, f"({clause}) AND title:{_phrase(query)}", modality, limit, "archive_trusted")


def nasa_image(web, query, modality, limit):
    data = web.json("https://images-api.nasa.gov/search", q=query, media_type="image", page_size=limit)
    rows = []
    for x in (data.get("collection") or {}).get("items", []):
        d = (x.get("data") or [{}])[0]
        links = [k for k in x.get("links") or [] if k.get("render") == "image" and k.get("href")]
        big = [k["href"] for k in links if "~large" in k["href"] or "~orig" in k["href"]] or [k["href"] for k in links if "~medium" in k["href"]] or [k["href"] for k in links]
        if d.get("nasa_id") and big:
            rows.append(row("nasa", d["nasa_id"], "image", "https://images.nasa.gov/details/" + d["nasa_id"].replace(" ", "%20"), title=clean(d.get("title"), 240),
                            description=clean(d.get("description")), creator=clean(d.get("photographer") or d.get("center"), 120), license_raw="NASA",
                            date=clean(d.get("date_created"), 30), media_url=big[0].replace("http://", "https://").replace(" ", "%20")))
    return rows


def existing(name, query, modality, limit):
    """Adaptadores productivos sin tocar. Devuelve sus candidatos en el formato común."""
    if modality == "image":
        from pipeline.media_sources.image_search import sources
        from pipeline.media_sources.image_search.alternatives import PROVIDERS as more
        plan = SimpleNamespace(subject=query, queries=[query], museum_query=query, kind="entity", date_start=None, date_end=None)
        out = []
        for c in {**sources.PROVIDERS, **more}[name](plan, {"status": "unresolved"})[:limit]:
            m = c["metadata"]
            out.append(row(name, c["id"], "image", c["url"], title=clean(m.get("title"), 240), description=clean(m.get("description")), creator=clean(m.get("creator"), 160),
                           license_raw=clean(m.get("license"), 120), date=clean(m.get("date"), 80), media_url=c.get("original_url") or c["image_url"]))
        return out
    from pipeline.media_sources.video_search.alternatives import PROVIDERS as more
    from pipeline.media_sources.video_search.providers import archive_search
    out = []
    for c in {"archive": archive_search, **more}[name](query, limit)[:limit]:
        out.append(row(name, c["id"], "video", c["url"], title=clean(c["title"], 240), description=clean(c["description"]), creator=clean(c["creator"], 160),
                       license_raw=clean(c["license"], 200), duration_s=c.get("duration_seconds")))
    return out


OWN = {"commons": commons, "commons_category": commons_category, "openverse": openverse, "archive_audio": archive_audio,
       "archive_field": archive_field, "archive_trusted": archive_trusted, "nasa_image": nasa_image}


def search(web, provider, query, modality, limit, trusted=()):
    if provider == "archive_trusted":
        return archive_trusted(web, query, modality, limit, trusted)[:limit]
    if provider in OWN:
        return OWN[provider](web, query, modality, limit)[:limit]
    return existing(provider, query, modality, limit)
