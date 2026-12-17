"""Validate the mod without a running game or proprietary files. Python 3.10+."""
from pathlib import Path
import csv,hashlib,math,sys,struct,xml.etree.ElementTree as XML
from collections import Counter
if not __debug__:raise RuntimeError('Run the checks without -O')
root=Path(__file__).resolve().parents[1]
mod=Path(sys.argv[1]) if len(sys.argv)>1 else root/'build/2-RedMile'
roles={'rm'+i for i in 'Runner Bruiser Lookout Breacher Marksman Cashier RoadCaptain Sentry'.split()}
surfaces=set('Mile Badge Pine Cinder Dune Iron Leather Smoke Rubber Soot Duck Amber Brass Steel Kerchief'.split())
def geometry(file,body,operator=False):
    raw=file.read_bytes()
    assert len(raw)<32*1024*1024
    pos=0
    def grab(n):
        nonlocal pos
        buf=raw[pos:pos+n];pos+=n
        assert len(buf)==n,file
        return buf
    def key():return grab(grab(1)[0]).decode('ascii')
    assert grab(4)==(b'RMC1' if body else b'RMG3')
    count=grab(1)[0]
    expected={"rmRada"} if operator else roles
    assert count==len(expected)
    totals=Counter()
    for _ in range(count):
        name=key()
        assert name in expected and name not in totals
        slots=set()
        pieces=grab(1)[0]
        assert 0<pieces<=(110 if body else 30)
        for i in range(pieces):
            slots.add(grab(1)[0])
            assert key() in (surfaces|({"Turquoise","Broadcast"} if operator else set()))
            n,k=struct.unpack('<2H',grab(4))
            assert 2<n<65535 and 0<k<50000
            totals[name]+=n
            for x,y,z,u,v in struct.iter_unpack('<5f',grab(20*n)):
                assert all(math.isfinite(a) and abs(a)<=1.001 for a in (x,y,z,u,v))
            for a,b,c in struct.iter_unpack('<HHH',grab(6*k)):
                assert max(a,b,c)<n and a!=b and b!=c and a!=c
        assert slots==set(range(14 if body else 3))
    assert pos==len(raw)
    return totals
def texture(f,icon=False):
    with f.open('rb') as data:h=data.read(33)
    assert h[:8]==bytes.fromhex('89504E470D0A1A0A') and h[12:16]==b'IHDR'
    w,y=struct.unpack_from('>II',h,16)
    assert 64<=w<=4096 and 64<=y<=4096 and h[24]==8
    assert h[25]==(6 if icon or f.name.endswith('_M.png') else 2),f
    if icon:assert w==y==160
def layout(file,k):
    rows=file.read_text(encoding='utf8').splitlines()
    tag,r=rows.pop(0).split()
    assert tag=='RMF1'
    blocks={};watch=[]
    for row in rows:
        typ,x,y,z,name,n=row.split()
        pos=tuple(map(int,(x,y,z)))
        if typ=='B':
            assert pos not in blocks
            blocks[pos]=name
        else:
            assert typ=='G' and name in roles
            watch.append(pos)
    assert len(blocks)==[567,671,999][k]
    assert sum(n.startswith('rmPost') for n in blocks.values())==k+3
    assert len(set(watch))==k+5
    for x,y,z in watch:
        assert (x,y-1,z) in blocks
        assert (x,y,z) not in blocks and (x,y+1,z) not in blocks
    print(file.name,len(blocks),'blocks',len(watch),'guard slots')
for k in range(3):layout(mod/'Forts'/f'Post{k}.rmf',k)
for f in (mod/'Config').glob('*.xml'):assert XML.parse(f).getroot().tag=='configs',f
assert XML.parse(mod/'ModInfo.xml').find('Name').get('value')=='2-RedMile'
lines=list(csv.DictReader((mod/'Config/Localization.csv').read_text(encoding='utf-8-sig').splitlines()))
assert len(lines)==len(set(row['Key'] for row in lines)) and all(row['english'] and row['russian'] for row in lines)
icons=list((mod/'UIAtlases/ItemIconAtlas').glob('*.png'))
assert len(icons)==14
for f in icons:texture(f,True)
g=mod/'Gear'
def read(suffix):
    return geometry(g/('RoadCrew'+suffix+'.rmc'),True)+geometry(g/('RoadKit'+suffix+'.rmg'),False)
close,far=read(''),read('Far')
assert 25000<geometry(g/'Radio.rmc',True,True)['rmRada']<60000
assert all(0<far[item]<close[item]*.4<68000 for item in roles)
assert (g/'Distance.sha256').read_text().splitlines()==[hashlib.sha256((g/s).read_bytes()).hexdigest() for s in ['RoadKit.rmg','RoadCrew.rmc']]
maps=list(g.glob('*.png'))+list((mod/'Forts').glob('*.png'))
assert len(maps)==37
for f in maps:texture(f)
for folder in ['HD','UHD']:
    directory=root/'packs'/folder
    if directory.is_dir():
        for f in maps:texture(directory/f.name)
print(len(lines),'localized entries,',len(maps),'maps,',sum(close.values()),'near vertices,',sum(far.values()),'far vertices')
