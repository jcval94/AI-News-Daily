"""Validate frozen metadata-only benchmark, not availability or permission."""
import json
from pathlib import Path
from urllib.parse import urlsplit

HERE=Path(__file__).resolve().parent
def load(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"))
def validate(data, probes, commons, versions):
    assert data['mode']=='metadata_only_nonproduction'
    assert data['story_approved'] is False and data['media_downloaded'] is False and data['paid_calls']==0
    rows=data['cases']
    assert [r['id'] for r in rows]==[f'R{i:02}' for i in range(1,16)]
    for r in rows:
        for k in ('image','video'):
            x=r[k]
            assert x['discovery'] in {'catalogue_exact','not_found'}
            assert x['downloaded'] is False and x['edit_ready'] is False
            assert bool(x['url'])==(x['discovery']=='catalogue_exact')
            if x['url']: assert urlsplit(x['url']).scheme=='https'
            assert all(x[f] for f in ('license','quality','note'))
    score={k:sum(r[k]['discovery']=='catalogue_exact' for r in rows) for k in ('image','video')}
    assert score=={'image':14,'video':14}
    assert [r['id'] for r in rows if not r['image']['url']]==['R05']
    assert [r['id'] for r in rows if not r['video']['url']]==['R02']
    head=[x for x in probes if 'status' in x]
    assert len(head)==9 and all(x['status']==200 and x['content_type']=='image/webp' for x in head)
    adapters=[x for x in probes if 'adapter' in x]
    assert len(adapters)==6 and sum(x.get('count',0)>0 for x in adapters)==2
    assert len(commons)==4 and all(x['head_http']==200 and x['repo_license_gate']['allowed'] for x in commons)
    assert len(versions)==2 and versions[0]['height']==609 and versions[1]['height']==857
    assert all(x['head_status']==200 for x in versions)
    assert sum(x['mime']=='image/jpeg' for x in commons)==3
    assert sum(x['mime']=='video/webm' for x in commons)==1
    return score
if __name__=='__main__':
    print("PASS",validate(load('cases.json'),load('probe_results.json'),load('commons_exact.json'),load('alaska_versions.json')))
