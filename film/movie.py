"""RED MILE // skippable 30 s cinematic, 24 fps. See docs for render switches."""
from pathlib import Path
D=Path(__file__).resolve().parent
for src in ['start','buildings','foliage','world']:
    exec(compile((D/(src+'.py')).read_text(),str(D/(src+'.py')),'exec'))
sc.frame_start=1;sc.frame_end=720;sc.name='КРАСНАЯ МИЛЯ   /   Короткий метр'
sc.render.fps=24
sc.view_settings.exposure=.19
sky_model()
exterior=collection('01    /    Семь миль')
vault=collection('Гарнизон',exterior)
grid,flags,fires,lamps,slots=fort_scene(vault,2,True,True)
road=urban(exterior)
sun(exterior,(.476,1,.28),4.65,(1,.362,.123),.087)
lighting(exterior,'Луна',(-8.2,-15.9,9.43),(-2,-6,1),2147,13,(.456,.624,1),.344)
lighting(exterior,'Скользящий свет',(9.85,-4.1,4.38),(1,-10,1),3414,8,(1,.272,.085),.43)
for x,y in [(-2.93,-15.5),(4.42,-20.6),(-4.22,-17.99)]:
    d=Factory(road,'Бочки',(x,y,-2.13));barrel(d,.64,.062,0,'Стоп');barrel(d,0,.381,0,'Панцирь',True);d.finish(.004)
    fires.append((x,y+.381,-1.13))
    lamps.append(bulb(road,'Огонь',(x,y+.381,-.803),(1,.25,.063),319,.34))
bulb(vault,'У въезда',(.096,-8.62,2.779),(1,.416,.183),278,.47)
bulb(vault,'Второй этаж',(0,4.35,5.807),(1,.472,.186),311,.57)
bulb(vault,'Канцелярия',(0,4.1,1.719),(1,.343,.143),285,.628)
cameras=collection('ОПТИКА')
def daily(where,o,w=960,h=540,n=8):
    target=film/'dailies'/(where+'.png');target.parent.mkdir(exist_ok=True)
    renderstill(o,target,w,h,n)
if os.getenv('TESTWORLD')=='1':
    for i,(loc,t,f) in enumerate([((-3.31,-29.4,-.638),(.6,-6,2.64),28),((-.655,-21.95,.66),(.46,-6,2.53),26),((3.08,-12.18,1.856),(.377,-8.88,2.123),29),((3.13,-8.9,5.08),(5,-6.39,5.18),45)]):
        daily('World%d'%i,cam3(cameras,'Preview',loc,t,f))
else:
    for src in ['motion','inserts','staging','edit']:
        exec(compile((D/(src+'.py')).read_text(),str(D/(src+'.py')),'exec'))
