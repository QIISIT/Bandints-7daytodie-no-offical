from zipfile import ZipFile
from lxml import etree as E
from pathlib import Path
import sys
dump=Path(sys.argv[1])
if not (dump/'buffs.xml').is_file():raise SystemExit("Pass the location of ConfigsDump as the first argument")
settings={'calm':(.5,1,12,25,1),'veterans':(1,2,6,15,2),'normal':(1,2,6,15,3),'hard':(2,4,4,10,3),'extreme':(3,6,2,6,3),'off':(0,0,1,45,1),'custom':(1.5,8,30,5,3)}
count=0
for f in Path('tmp').glob('*.zip'):
  rate,chance,level,mins,skill=settings[f.stem.replace('-only','')]
  tables={n:E.parse(str(dump/(n+'.xml'))) for n in ['buffs','entitygroups','spawning','entityclasses']}
  with ZipFile(f) as z:
    assert z.testzip() is None
    for name in z.namelist():
        assert name.startswith('3-RedMileRules/')
        x=E.fromstring(z.read(name))
        if name.endswith('/ModInfo.xml'):
            assert x.find('Name').get('value')=='3-RedMileRules'
            continue
        if name.endswith('/WorldGeneration.xml'):
            size={'off':0,'custom':4}.get(f.stem.replace('-only',''),-1)
            assert x.tag=='RedMileWorld' and int(x.get('sites'))==size
            continue
        td=tables[Path(name).stem]
        for op in x:
            dst=td.xpath(op.get('xpath'));assert len(dst)>0,(name,op.get('xpath'))
            if op.tag=='set':
                assert len(dst)==(6 if "RMSkill" in op.get('xpath') else 1) and all(k.is_attribute for k in dst)
                for q in dst:q.getparent().set(q.attrname,op.text)
            elif op.tag=='remove':
                for e in dst:e.getparent().remove(e)
            else:raise ValueError(op.tag)
  r=tables['buffs']
  mode,spacing,days={'off':(0,240,1),'custom':(2,2200,60)}.get(f.stem.replace('-only',''),(1,520,5))
  for name,v in [('RMForts',mode),('RMFortSpacing',spacing),('RMFortDays',days),('RMAmbushChance',chance),('RMAmbushLevel',level),('RMSkill',skill)]:
    vals=tables['entityclasses'].xpath('//entity_class/property[@name="%s"]/@value'%name)
    assert len(vals)>0 and all(int(q)==v for q in vals),(name,v,vals)
  values=[0,90,100,0,15,0,1,6] if f.stem.startswith("custom") else [1, 12, 6, 1, 70, 1, 1, 0]
  for key,value in zip(['RMPatrols', 'RMPatrolMinutes', 'RMPatrolLevel', 'RMTrucks', 'RMDropChance', 'RMBaseWars', 'RMBaseMoon', 'RMMoonMax'],values):
    assert tables['entityclasses'].xpath('//entity_class[@name="rmRunner"]/property[@name="%s"]/@value'%key)==[str(value)]
  assert int(r.xpath('//buff[@name="rmQuiet"]/duration/@value')[0])==mins*60
  sp=tables['spawning']
  assert len(sp.xpath('//spawn[starts-with(@entitygroup,"rmMile")]'))==(8 if rate else 0)
  assert (not sp.xpath('//spawn[starts-with(@entitygroup,"npcSdcsBanditGroup")]'))==f.stem.endswith('-only')
  assert sp.xpath('//spawn[starts-with(@entitygroup,"npcSdcsSurvivorGroup")]')
  if rate:
    for zone,b in zip(('Pine','Ash','Sand','Snow','Waste','Night'),(5,9,12,13,17,8)):
        g=tables['entitygroups'].xpath('//entitygroup[@name="rmMile'+zone+'"]')[0]
        t=sum(float(c.get('p')) for c in g.findall('e'))
        assert abs(b*100/t-rate*b)<.001,(f,zone,t)
  count+=1
assert count==14,count
print('OK',count,'ZIP and XML variants')
