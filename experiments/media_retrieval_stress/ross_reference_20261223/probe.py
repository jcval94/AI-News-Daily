import json,concurrent.futures,urllib.request, urllib.error, time
from types import SimpleNamespace
from pipeline.media_sources.image_search import sources
from pipeline.media_sources.video_search import providers
from pipeline.licenses import assess_license
rows=[{"image":"https://www.twoinchbrush.com/images/painting287.webp","title":"Winter Moon","season":"1","episode":"6","video":"https://www.youtube.com/watch?v=loAzRUzx1wI"},{"image":"https://www.twoinchbrush.com/images/painting263.webp","title":"Night Light","season":"3","episode":"8","video":"https://www.youtube.com/watch?v=l141Y0x8om0"},{"image":"https://www.twoinchbrush.com/images/painting265.webp","title":"Campfire","season":"3","episode":"10","video":"https://www.youtube.com/watch?v=L5bXkI0-pEg"},{"image":"https://www.twoinchbrush.com/images/painting211.webp","title":"Mountain Splendor","season":"7","episode":"8","video":"https://www.youtube.com/watch?v=GhOGZMpPUSE"},{"image":"https://www.twoinchbrush.com/images/painting118.webp","title":"On a Clear Day","season":"14","episode":"8","video":"https://www.youtube.com/watch?v=e63Cgln6Yag"},{"image":"https://www.twoinchbrush.com/images/painting81.webp","title":"Morning Walk","season":"17","episode":"11","video":"https://www.youtube.com/watch?v=pSvgNkQdR2Y"},{"image":"https://www.twoinchbrush.com/images/painting306.webp","title":"Crimson Tide","season":"23","episode":"12","video":"https://www.youtube.com/watch?v=Y7SDU4i6Fco"},{"image":"https://www.twoinchbrush.com/images/painting317.webp","title":"Rowboat on the Beach","season":"24","episode":"10","video":"https://www.youtube.com/watch?v=hfvhXOvg43w"},{"image":"https://www.twoinchbrush.com/images/painting378.webp","title":"Mountain Lake Falls","season":"29","episode":"6","video":"https://www.youtube.com/watch?v=dNEp3hoHSDI"}]
def head(r):
 try:
  req=urllib.request.Request(r['image'],method='HEAD',headers={'User-Agent':'AI-News-Daily-media-research/1.0'})
  with urllib.request.urlopen(req,timeout=12) as x:
   return {'title':r['title'],'url':r['image'],'status':x.status,'content_type':x.headers.get('Content-Type'),'length':x.headers.get('Content-Length')}
 except urllib.error.HTTPError as e:return {'title':r['title'],'url':r['image'],'status':e.code}
 except Exception as e:return {'title':r['title'],'url':r['image'],'error':type(e).__name__}
def commons(q):
 try:
  rs=sources.commons(SimpleNamespace(queries=[q]),{})
  return {'adapter':'commons','query':q,'count':len(rs),'sample':[{'title':x.get('metadata',{}).get('title'),'license':x.get('metadata',{}).get('license'),'url':x.get('url')} for x in rs[:5]]}
 except Exception as e:return {'adapter':'commons','query':q,'error':sources.safe_error(e)}
def archive(q):
 try:
  rs=providers.archive_search(q,5)
  return {'adapter':'archive','query':q,'count':len(rs),'sample':[{'title':x.get('title'),'license':x.get('license'),'url':x.get('url')} for x in rs[:5]]}
 except Exception as e:return {'adapter':'archive','query':q,'error':providers.safe_error(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 fs=[ex.submit(head,r) for r in rows]+[ex.submit(commons,q) for q in ('Bob Ross Alaska painting','Denali mountain','Campfire Bob Ross')]+[ex.submit(archive,q) for q in ('Bob Ross Campfire','Bob Ross Peapod','Bob Ross Alaska Air Force')]
 output=[f.result() for f in fs]
print(json.dumps(output,indent=2,ensure_ascii=False))

