"""Build one self-contained, offline guide with a local XML preset generator."""
from pathlib import Path
import base64
r=Path(__file__).resolve().parent
d=(r/'template.html').read_text(encoding='utf8')
for key in ['controls.js','gui.js','style.css']:
    d=d.replace('@@'+key+'@@',(r/key).read_text(encoding='utf8'))
def data(file):
    return 'data:image/'+file.suffix[1:]+';base64,'+base64.b64encode(file.read_bytes()).decode('ascii')
mod=r.parent/('mod' if (r.parent/'mod').exists() else 'build')/'2-RedMile'
for key in ['rmTag','rmCall','rmBlack','rmMap','rmCache','rmBeacon','rmIntel','rmLetter','rmPledgeMile','rmPledgeBreakers','rmFollow','rmHold']:
    d=d.replace('@@'+key+'@@',data(mod/'UIAtlases/ItemIconAtlas'/(key+'.png')))
for key,file in [('signs','signs'),('sitea','roadblock'),('siteb','relay'),('sitec','vault')]:
    d=d.replace('@@'+key+'@@',data(r.parent/'docs/images'/(file+'.png')))
for key in ['rada','lineup']:
    d=d.replace('@@'+key+'@@',data(r.parent/'docs/images'/(key+'.webp')))
assert '@@' not in d
(r/'START.html').write_text(d,encoding='utf8')
print('HTML',len(d.encode()))
