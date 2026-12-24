"""Fetch two file-history records and their HEAD status, never media bytes."""
import json, urllib.request, urllib.error
from pipeline.media_sources.image_search.sources import api
r=api('https://commons.wikimedia.org/w/api.php',action='query',format='json',formatversion=2,prop='imageinfo',iiprop='url|size|timestamp',iilimit=2,titles='File:Bob Ross Alaska Painting.jpg')
out=[]
for x in r['query']['pages'][0]['imageinfo']:
    a={k:x[k] for k in ('timestamp','width','height','size','url')}
    req=urllib.request.Request(a['url'],method='HEAD',headers={'User-Agent':'AI-News-Daily-media-research/1.0'})
    try:
        with urllib.request.urlopen(req,timeout=12) as r:a['head_status']=r.status
    except urllib.error.HTTPError as e:a['head_status']=e.code
    except Exception as e:a['error']=type(e).__name__
    out.append(a)
print(json.dumps(out,indent=2))
