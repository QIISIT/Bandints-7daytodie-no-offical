"""Cross-check the quest, presets, recipes, F1 reference and authored POIs.

This check runs on a clean checkout with Python 3.10+. Pass the path to
2-RedMile to additionally compare a staged build with its source inputs.
"""
from pathlib import Path
import csv
import re
import struct
import sys
import xml.etree.ElementTree as ET
if not __debug__:
    raise RuntimeError('Run checks without -O')
root = Path(__file__).resolve().parents[1]
mod = root / 'mod/2-RedMile'
config = mod / 'Config'
def read(path):
    return path.read_text(encoding='utf-8-sig')
def table(file, item, key='name'):
    rows = list(ET.parse(config / (file+'.xml')).iter(item))
    out = {n.attrib[key]: n for n in rows}
    assert rows and len(out) == len(rows), file
    return out
def prop(row, name):
    values = [x.get('value') for x in row.iter('property') if x.get('name') == name]
    assert len(values)==1, (name,values)
    return values[0]

for name in ('2-RedMile','4-RedMileIntro'):
    info = ET.parse(root/'mod'/name/'ModInfo.xml')
    assert info.find('Name').get('value') == name
    assert info.find('Version').get('value') == '0.10.0.0'
with (config/'Localization.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
    strings = {r['Key']:r for r in rows}
    assert len(strings)==len(rows)
    assert all(r['english'] and r['russian'] and None not in r for r in rows)

items = table('items','item')
recipes = table('recipes','recipe')
buffs = table('buffs','buff')
entities = table('entityclasses','entity_class')
quest = table('quests','quest','id')['rmRepeat']
assert prop(items['rmLetter'],'QuestGiven') == 'rmRepeat'
assert prop(quest,'repeatable') == 'false' and prop(quest,'shareable') == 'false'
assert prop(quest,'cvar')=='rmRadaRead'
assert [(prop(obj,'phase'),prop(obj,'buff')) for obj in quest.findall('objective')] == [
    ('1','rmRadaFree'),('2','rmRadaSafe')]
assert {'rmRadaFree','rmRadaSafe','rmPactMile','rmPactBreakers'} <= buffs.keys()
assert 'rmRadaSignal' in table('nav_objects','nav_object_class')
assert entities['rmRoadTruck'].get('extends') == 'vehicleTruck4x4'
assert 'rmRada' in entities
orders = {'rmPledgeMile':'rmJoinMile','rmPledgeBreakers':'rmJoinBreakers',
          'rmRelease':'rmResign','rmFollow':'rmWingCall','rmHold':'rmWingHold',
          'rmDismiss':'rmWingStop'}
for name,request in orders.items():
    effects = list(items[name].iter('triggered_effect'))
    assert [e.get('buff') for e in effects if e.get('action')=='AddBuff']==[request]
    assert request in buffs and request in read(root/'src/Team.cs')
    cost = {i.get('name'):int(i.get('count')) for i in recipes[name].findall('ingredient')}
    expected = {'resourcePaper':1}
    if name.startswith('rmPledge'):
        expected.update(resourceCloth=2,rmTag=1)
    assert cost==expected
for name in [*orders,'rmLetter']:
    assert name in strings and prop(items[name],'DescriptionKey') in strings
    icon = prop(items[name],'CustomIcon')
    assert (mod/'UIAtlases/ItemIconAtlas'/(icon+'.png')).read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
for buff,duration in [('rmPactLock','180'),('rmWingRest','300')]:
    assert buffs[buff].find('duration').get('value')==duration
defaults={'RMPatrols':'1','RMPatrolMinutes':'12','RMPatrolLevel':'6','RMTrucks':'1',
          'RMDropChance':'70','RMBaseWars':'1','RMBaseMoon':'1','RMMoonMax':'0'}
for name,value in defaults.items():
    assert prop(entities['rmRunner'],name)==value
    assert name in read(root/'guide/controls.js')
print('Campaign: one non-repeatable quest, two phases, six orders and default settings OK')

for n in range(3):
    station = 'rm_station_0'+str(n+1)
    path=mod/'Prefabs/POIs'
    base=path/station
    data=ET.parse(base.with_suffix('.xml')).getroot()
    assert prop(data,'Tags')=='redmile' and prop(data,'YOffset')=='-1'
    dims=tuple(map(int,prop(data,'PrefabSize').split(',')))
    tts=base.with_suffix('.tts').read_bytes()
    assert tts[:4]==b'tts\0' and struct.unpack_from('<HHH',tts,8)==dims==(25,18,25)
    assert base.with_suffix('.blocks.nim').stat().st_size>100
    assert base.with_suffix('.ins').stat().st_size>0
    blocks=[line.split() for line in read(mod/f'Forts/Post{n}.rmf').splitlines() if line.startswith('B ')]
    coords={tuple(map(int,row[1:4])):row[4] for row in blocks}
    assert len(coords)==len(blocks)
    assert all(abs(x)<=12 and 0<=y<15 and abs(z)<=12 for x,y,z in coords)
    rx=(-4,-5,-2)[n]
    assert (rx,0,5) in coords and all((rx,y,5) not in coords for y in (1,2)), station
    chests=[name for name in coords.values() if name.startswith('rmPost')]
    assert len(chests)==n+3 and len(set(chests))==len(chests), station
    assert {'rmPostTake','rmPostAid','rmPostAmmo'}<=set(chests)
    print(station, 'blocks',len(blocks),'chests',len(chests),'radio floor',coords[rx,0,5])

# Console aliases (including implicit status and numeric examples) are
# described once in each reference. The game also owns its own commands.
commands=set()
for name in ('COMMANDS.md','COMMANDS.en.md'):
    rows=re.findall(r'^\| `(redmile[^`]+)` \|',read(root/'docs'/name),re.M)
    assert len(set(rows))==len(rows)==32,name
    if commands: assert commands==set(rows),name
    commands=set(rows)
template=read(root/'guide/template.html')
assert {cmd for cmd in re.findall('<code>(redmile[^<]+)</code><button data-copy>',template)}==commands
console=read(root/'src/Console.cs')
assert {cmd.split()[1] for cmd in commands} - {'help'} == set(re.findall(r'case "([a-z]+)"',console))
assert 'IsExecuteOnClient {get{return false;}}' in console
assert 'DefaultPermissionLevel {get{return 0;}}' in console
print('F1: English, Russian, offline guide and console dispatch agree on all 32 examples')

if len(sys.argv)>1:
    target=Path(sys.argv[1])
    for src in mod.rglob('*'):
        if src.is_file():
            assert (target/src.relative_to(mod)).read_bytes()==src.read_bytes(),src
    assert (target/'RedMile.dll').read_bytes()[:2]==b'MZ'
    print('All staged campaign inputs match the checkout')
