import json,urllib.request,urllib.error
from pipeline.media_sources.image_search.sources import api
from pipeline.licenses import assess_license
titles=['File:Bob Ross circa 1985.jpg','File:Bob Ross Alaska Painting.jpg','File:Denali (Mt McKinley).jpg','File:Denali orbit with path names, PeakNav 3D terrain render.webm']
try:
 r=api('https://commons.wikimedia.org/w/api.php',action='query',format='json',formatversion=2,prop='imageinfo',iiprop='url|size|mime|extmetadata',titles='|'.join(titles),iiextmetadatalanguage='en')
 result=[]
 for p in r.get('query',{}).get('pages',[]):
  info=(p.get('imageinfo') or [{}])[0]
  ext=info.get('extmetadata',{})
  lic=ext.get('LicenseShortName',{}).get('value','')
  a={'title':p.get('title'),'url':info.get('descriptionurl'),'media_url':info.get('url'),'width':info.get('width'),'height':info.get('height'),'size':info.get('size'),'mime':info.get('mime'),'license':lic,'license_url':ext.get('LicenseUrl',{}).get('value',''),'restrictions':ext.get('Restrictions',{}).get('value',''),'repo_license_gate':assess_license('commons',lic)}
  try:
   req=urllib.request.Request(info['url'],method='HEAD',headers={'User-Agent':'AI-News-Daily-media-research/1.0'})
   with urllib.request.urlopen(req,timeout=12) as resp:a['head_http']=resp.status
  except urllib.error.HTTPError as e:a['head_http']=e.code
  except Exception as e:a['head_error']=type(e).__name__
  result.append(a)
except Exception as e:result={'error':type(e).__name__+': '+str(e)}
print(json.dumps(result,indent=2,ensure_ascii=False))
