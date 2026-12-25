"""HTTP con caché en disco, ritmo y reintentos limitados. Solo HTTPS y solo dominios conocidos."""
from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "AILabs-script-to-media/1.0 (https://github.com/jcval94/AI-News-Daily; laboratorio experimental)"
API_HOSTS = ("commons.wikimedia.org", "api.openverse.org", "archive.org", "images-api.nasa.gov", "www.wikidata.org", "www.youtube.com", "vimeo.com", "db.ygoprodeck.com")      # YouTube y Vimeo: solo su ficha pública (oEmbed)
MEDIA_HOSTS = ("upload.wikimedia.org", "archive.org", "staticflickr.com", "cdn.freesound.org", "images-assets.nasa.gov",
               "loc.gov", "images.metmuseum.org", "www.artic.edu")


class Limited(RuntimeError):
    """El proveedor pidió parar (401, 403, 429)."""


def allowed(url: str, hosts) -> str:
    p = urllib.parse.urlsplit(url)
    host = p.hostname or ""
    if p.scheme != "https" or p.username or p.port not in (None, 443) or not any(host == h or host.endswith("." + h) for h in hosts):
        raise ValueError(f"dominio no permitido: {host}")
    return url


class _Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, hosts):
        self.hosts = hosts

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if newurl.startswith("http://"):
            newurl = "https://" + newurl[7:]
        allowed(newurl, self.hosts)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class Web:
    def __init__(self, cache: Path, pause: float = 1.0):
        self.cache, self.pause, self.last = Path(cache), pause, {}
        self.cache.mkdir(parents=True, exist_ok=True)
        self.requests = self.cache_hits = self.bytes = 0
        self.down = {}
        self.raw_hits = None      # lo que devolvió el proveedor antes de filtrar por tipo de archivo

    def _wait(self, host):
        gap = self.pause - (time.monotonic() - self.last.get(host, 0))
        if gap > 0:
            time.sleep(gap)
        self.last[host] = time.monotonic()

    def _open(self, url, hosts, timeout, tries=2):
        host = urllib.parse.urlsplit(url).hostname
        for attempt in range(tries):
            self._wait(host)
            self.requests += 1
            try:
                req = urllib.request.Request(allowed(url, hosts), headers={"User-Agent": UA})
                return urllib.request.build_opener(_Redirect(hosts)).open(req, timeout=timeout)
            except urllib.error.HTTPError as error:
                if error.code in (429, 500, 502, 503, 504) and attempt + 1 < tries:
                    wait = error.headers.get("Retry-After", "")
                    pause = int(wait) if wait.isdigit() else 5 * 3 ** attempt
                    if pause <= 60:                          # si pide más, se respeta y se deja de insistir
                        time.sleep(pause)
                        continue
                if error.code in (401, 403, 429):
                    raise Limited(f"HTTP {error.code}") from None
                raise RuntimeError(f"HTTP {error.code}") from None
            except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
                if attempt + 1 == tries:
                    raise RuntimeError(f"red: {type(error).__name__}") from None
                time.sleep(3 * (attempt + 1))

    def json(self, base: str, **params) -> dict:
        url = base + ("?" + urllib.parse.urlencode(params, doseq=True) if params else "")
        path = self.cache / (hashlib.sha256(url.encode()).hexdigest()[:32] + ".v2.json")
        if path.exists():
            self.cache_hits += 1
            return json.loads(path.read_text("utf-8"))
        with self._open(url, API_HOSTS, 40) as response:
            raw = response.read(12_000_001)
        if len(raw) > 12_000_000:
            raise RuntimeError("respuesta demasiado grande")
        data = json.loads(raw)
        if isinstance(data, dict) and data.get("error"):
            detail = data["error"]
            raise RuntimeError("API: " + str(detail.get("info") or detail.get("code") if isinstance(detail, dict) else detail)[:160])
        path.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
        return data

    def download(self, url: str, target: Path, limit: int, wall: float = 240) -> dict:
        started, digest, size = time.monotonic(), hashlib.sha256(), 0
        partial = target.with_name(target.name + ".part")
        with self._open(url, MEDIA_HOSTS, 60) as response, partial.open("wb") as out:
            if int(response.headers.get("Content-Length") or 0) > limit:
                raise RuntimeError("supera el límite de tamaño")
            while chunk := response.read(1 << 18):
                size += len(chunk)
                if size > limit:
                    raise RuntimeError("supera el límite de tamaño")
                if time.monotonic() - started > wall:
                    raise RuntimeError("supera el límite de tiempo")
                digest.update(chunk)
                out.write(chunk)
        if not size:
            raise RuntimeError("archivo vacío")
        partial.replace(target)
        self.bytes += size
        return {"bytes": size, "sha256": digest.hexdigest(), "seconds": round(time.monotonic() - started, 2)}
