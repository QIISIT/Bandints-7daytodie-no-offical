"""Build the offline diagnostic with a small, explicit hash allowlist."""
from pathlib import Path
import hashlib,base64,json,re
here=Path(__file__).resolve().parent
import argparse
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--mods',type=Path,required=True,help='Local folder with 0-SCore and 0-XNPCCore')
cli.add_argument('--output',type=Path,default=here/'CHECK.html')
args=cli.parse_args()
w=here.parent
mods=w/'build'
vendor=args.mods
def asset(p):
 return base64.b64encode(p.read_bytes()).decode()
def files(d):
 if d.is_symlink() or any(f.is_symlink() for f in d.rglob('*')):raise ValueError('Unexpected link')
 return [f for f in sorted(d.rglob('*')) if f.is_file() and not f.name in ['START.html','LICENSE.md'] and not set(f.relative_to(d).parts).intersection({'docs','HD','UHD'})]
def index(d, paths):
 if any(f.suffix.lower() not in ('.xml','.csv','.png','.rmc','.rmg','.rmf','.dll','.sha256','.webm','.wav','.tts','.nim','.ins') for f in paths):raise ValueError('Unexpected build artifact')
 return {str(f.relative_to(d).as_posix()):[f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest()] for f in paths}
for item in ('RedMile.webm','88.7.wav','RedMileIntro.dll'):
 if not (mods/'4-RedMileIntro'/item).is_file():raise SystemExit('Build the full intro first')
groups={'0-SCore':index(vendor/'0-SCore',[vendor/'0-SCore'/n for n in ['ModInfo.xml','SCore.dll']]),
        '0-XNPCCore':index(vendor/'0-XNPCCore',[vendor/'0-XNPCCore'/n for n in ['ModInfo.xml','NPCSdcsCharacters.dll','1-XNPCVoiceControl.dll']]),
        '2-RedMile':index(mods/'2-RedMile',files(mods/'2-RedMile')),
        '2-RedMile/HD':index(w/'packs/HD',files(w/'packs/HD')),
        '2-RedMile/UHD':index(w/'packs/UHD',files(w/'packs/UHD')),
        '4-RedMileIntro':index(w/'build/4-RedMileIntro',files(w/'build/4-RedMileIntro'))}
html=(here/'page.html').read_text()
js=(here/'inspect.js').read_text().replace('/*@@index@@*/ {}',json.dumps(groups,separators=(',',':')))
key=base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
html=html.replace('@@hash@@',key).replace('@@script@@',js).replace('@@radio@@',asset(mods/'2-RedMile/UIAtlases/ItemIconAtlas/rmIntel.png'))
if '@@' in html or re.search(r'(?i)https?:|file:/+|/(?:home|mnt|Users)/',html):
    raise ValueError('Unresolved placeholder or nonportable URL in offline checker')
args.output.write_text(html,encoding='utf8')
print('Offline check',len(html),[(k,len(v)) for k,v in groups.items()])
