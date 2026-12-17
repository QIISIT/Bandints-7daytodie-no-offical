"""Local build for Red Mile. Uses game assemblies only as compiler references."""
from pathlib import Path
import argparse, os, shutil, subprocess, sys, zipfile
ROOT=Path(__file__).resolve().parent
MOD='2-RedMile'
INTRO='4-RedMileIntro'
DEST=ROOT/'build'/MOD
FLAGS=['-langversion:7.2','-target:library','-platform:anycpu','-optimize+','-warn:4','-debug-']
COMMON=['Assembly-CSharp','UnityEngine.CoreModule','UnityEngine','LogLibrary','Assembly-CSharp-firstpass','netstandard','MemoryPack']
def run(args):
    subprocess.run([str(a) for a in args],cwd=ROOT,check=True)
def asset_names():
    yield 'Gear/Distance.sha256'
    yield 'Gear/Radio.rmc'
    for extension in ['.rmc','.rmg']:
        for lod in ['','Far']:
            yield 'Gear/'+('RoadKit' if extension=='.rmg' else 'RoadCrew')+lod+extension
    for family in 'Mile Badge Pine Dune Cinder Kerchief Leather Brass Iron Duck Amber Signs Patina Breaker Icewrap'.split():
        folder='Forts' if family=='Signs' else 'Gear'
        for k in ('C' if family in ('Dune','Cinder','Icewrap','Patina') else 'CNM'):
            yield f'{folder}/{family}_{k}.png'
def unpack_assets(package):
    # Only read known asset entries, without extracting DLLs or trusting member paths.
    with zipfile.ZipFile(package) as arc:
        for name in asset_names():
            expected=MOD+'/'+name
            f=arc.getinfo(expected)
            if f.file_size<=0 or f.file_size>32*1024*1024 or arc.namelist().count(expected)!=1:
                raise ValueError('Unexpected member '+expected)
            target=DEST/name
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(arc.read(f))
def compile_code(root,compiler,mono,film):
    managed=next((root/(k+'_Data')/'Managed' for k in ('7DaysToDie','7DaysToDieServer') if (root/(k+'_Data')/'Managed/Assembly-CSharp.dll').is_file()),None)
    if not managed:raise SystemExit('Select the folder containing the Steam game or the dedicated server.')
    harmony=root/'Mods/0_TFP_Harmony/0Harmony.dll'
    def compile_one(mod,project,name,extra,refs):
        output=ROOT/'build'/mod
        libs=[managed/(r+'.dll') for r in COMMON+['UnityEngine.'+x+'Module' for x in extra]]
        for path in libs:
            if not path.is_file():raise SystemExit('Missing local reference '+path.name)
        args=([mono] if mono else [])+[compiler]+FLAGS+['-out:'+str(output/(name+'.dll'))]
        args+=['-r:'+str(r) for r in libs+refs]
        run(args+sorted((ROOT/project).glob('*.cs')))
    if not harmony.is_file():raise SystemExit('Missing the game-supplied 0_TFP_Harmony folder.')
    compile_one(MOD,'src','RedMile',['Animation','ImageConversion','Physics','Vehicles'],[harmony,'System.Xml.Linq.dll'])
    if film:compile_one(INTRO,'intro','RedMileIntro',['Audio','IMGUI','Video','TextRendering'],[])
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game',type=Path,help='Steam game or dedicated server folder')
    p.add_argument('--compiler',default=shutil.which('mcs') or shutil.which('csc'),help='mcs or csc supporting C# 7.2')
    p.add_argument('--mono',help='Optional Mono runtime for an explicit mcs.exe')
    p.add_argument('--prepare',action='store_true',help='Prepare XML, icons and layouts for local art work only')
    p.add_argument('--from-zip',type=Path,help='Reuse original art from the same ModOnly release instead of regenerating it')
    p.add_argument('--packs',action='store_true',help='Generate optional HD and UHD sets with C++17 and Cairo')
    p.add_argument('--intro',action='store_true',help='Build the optional intro module too')
    p.add_argument('--webm',type=Path,help='Local RedMile.webm for --intro')
    p.add_argument('--wav',type=Path,help='Stereo 48 kHz 16-bit PCM 88.7.wav for the intro player')
    a=p.parse_args()
    if not a.prepare and (not a.game or not a.compiler):p.error('Need --game and mcs or csc on PATH or via --compiler')
    if a.packs and a.from_zip:p.error('HD generation requires native material generation')
    if (a.webm or a.wav) and not a.intro:p.error('--webm and --wav require --intro')
    if a.prepare and (a.intro or a.packs or a.from_zip):p.error('--prepare is a standalone option')
    if (ROOT/'build').is_symlink():raise SystemExit('The build output must be a local folder.')
    for name in [MOD]+([INTRO] if a.intro else []):
        target=ROOT/'build'/name
        if target.exists() and (target.is_symlink() or any(f.is_symlink() for f in target.rglob('*'))):
            raise SystemExit('Refusing to follow links in the output folder')
        shutil.copytree(ROOT/'mod'/name,target,dirs_exist_ok=True)
    if a.prepare:return
    if a.from_zip:unpack_assets(a.from_zip)
    else:
        for k in ('textures','bodies','signs'):run(['sh','textures/make-'+k+'.sh'])
        for k in ('gear','people','station','distance'):run([sys.executable,'textures/'+k+'.py'])
        if a.packs:run(['sh','textures/make-packs.sh'])
    compile_code(a.game.resolve(),a.compiler,a.mono,a.intro)
    if a.webm:shutil.copyfile(a.webm,ROOT/'build'/INTRO/'RedMile.webm')
    if a.wav:shutil.copyfile(a.wav,ROOT/'build'/INTRO/'88.7.wav')
    if a.intro and not (ROOT/'build'/INTRO/'88.7.wav').exists():
        print('Add 88.7.wav for dedicated PCM playback. Otherwise only the audio in the video is available.')
    for name in asset_names():
        if not (DEST/name).is_file():raise SystemExit('Missing '+name)
    print('Ready in build/'+MOD)
    if a.intro and not (ROOT/'build'/INTRO/'RedMile.webm').exists():
        print('Intro DLL compiled. Add RedMile.webm before installing the optional module.')
if __name__=='__main__':main()
