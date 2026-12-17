# Macro photography sets and original engraved lettering.
import subprocess as sp
fonts={}
def lettering(c,t,loc,width,key,sizeY=None,d=.003,r=.001,orientation=(0,0,0),parent=None,bold=True,spacing=1):
    if bold not in fonts:
        choice=os.environ.get('FONT_TITLE' if bold else 'FONT_MONO')
        if not choice:
            fname='OpenSans-CondensedExtraBold.ttf' if bold else 'DejaVuSansMono-Bold.ttf'
            choice=Path('/usr/share/fonts/TTF')/fname
            if not choice.is_file():choice=sp.check_output(['fc-match','-f','%{file}','sans:bold' if bold else 'mono:bold'],text=True)
        fonts[bold]=b.data.fonts.load(str(choice),check_existing=True)
    txt=b.data.curves.new(t,'FONT');txt.body=t;txt.font=fonts[bold];txt.space_character=spacing
    txt.align_x='CENTER';txt.align_y='CENTER';txt.extrude=d;txt.bevel_depth=r;txt.bevel_resolution=2;txt.resolution_u=7
    o=b.data.objects.new(t,txt);c.objects.link(o)
    txt.materials.append(mats[key]);b.context.view_layer.update()
    factor=width/max(.001,o.dimensions.x)
    o.scale=(factor,factor if sizeY is None else sizeY/max(.001,o.dimensions.y),factor)
    o.rotation_euler=orientation;o.location=loc;o.parent=parent
    return o
def pull(c,source,starts,coord,orient,scale):
    with b.data.libraries.load(str(art/source),link=False) as (library,target):
        target.collections=[name for name in library.collections if name.startswith(starts)][:1]
    sub=target.collections[0];c.children.link(sub)
    root=next(o for o in sub.objects if o.parent is None and o.type=='EMPTY')
    root.location=coord;root.rotation_euler=orient;root.scale=(scale,)*3
    return sub,root
def grainstage(name,pos):
    c=collection(name)
    f=Factory(c,'Импровизированный стол',pos)
    for i in range(-4,5):
        f.cube('Доска' if i%2 else 'Фанера',(0,i*.709,-.128),9.2,.695,.246)
        for x in [-1.83,1.48]:
            for dy in [-.263,.247]:f.rod('Графит',(x,i*.709+dy,-.03),(x,i*.709+dy,.008),.03,n=12)
    f.cube('Антрацит',(0,0,4.12),12,13,.08)
    f.cube('Графит',(0,3.58,2.04),14,.12,4.2)
    f.cube('Антрацит',(5.52,0,2.04),.11,14,4.16)
    f.cube('Антрацит',(-5.52,0,2.04),.11,14,4.16)
    f.finish(.009)
    return c
def cartridge(f,p,a,live=True,scale=1):
    axis=V(a).normalized();center=V(p)
    for start,stop,r0,r1,ink in [
        (-.031,-.026,.009,.009,'Никель'),(-.026,.017,.0085,.0083,'Эмаль'),
        (.017,.022,.0083,.0057,'Эмаль'),(.022,.028,.0057,.0057,'Эмаль'),(.028,.045,.0053,.001,'Руда')]:
        if live or start<.028:
            f.rod(ink,center+axis*start*scale,center+axis*stop*scale,r0*scale,r1*scale,12)
radio=V((152,1,6.72))
setA=grainstage('03    /    Частота',radio)
rc,rroot=pull(setA,'RedMile-Radio.blend','rmIntel',radio+V((-.062,.053,.194)),(.045,0,-.183),.99)
needle=next(o for o in rc.objects if o.name.startswith('Засечка'))
for k,x in [(80,-.227),(102,-.23),(117,-.121),(127,.225),(131,.224),(139,.022),(142,.106),(148,.083),(153,.091),(162,.088)]:
    move(needle,(x,.231,.313),k)
dial=pivot('Настройка',rc,rroot,(.246,-.164,.327))
for obj in list(rc.objects):
    if not obj.name.startswith(('Метка','Ручка')):continue
    offset=obj.location.copy()-dial.location
    obj.parent=dial;obj.location=offset
for k,a in [(90,1.16),(113,.77),(126,-1.47),(137,.02),(144,-.61),(152,-.44)]:
    dial.rotation_euler.z=a;kv(dial,'rotation_euler',k)
label=lettering(setA,'88.7',(0,.494,.252),.219,'Шкала',d=.008,parent=rroot,bold=False,spacing=1.05)
lettering(setA,'RM / RX-7',(-.203,-.343,.245),.229,'Полоса',parent=rroot,bold=False)
eye=Factory(setA,'Индикатор',parent=rroot)
eye.rod('Сигнал',(.33,.496,.226),(.33,.496,.266),.034,n=16);eye.finish()
indicator=bulb(setA,'Найден сигнал',(.33,.496,.274),(1,.032,.013),0,.048,rroot)
for k,amp in [(88,0),(118,0),(119,1.4),(121,.048),(129,.06),(131,2.7),(135,.027),(139,.92),(143,.077),(146,2.63),(165,1.64),(168,2.41),(176,.01)]:indicator.data.energy=amp;kv(indicator.data,'energy',k)
lighting(setA,'Шкала',tuple(radio+V((-.18,.53,1.139))),tuple(radio),11,.91,(1,.52,.156),.259)
lighting(setA,'Ключ',tuple(radio+V((-1.88,-.57,2.39))),tuple(radio),96,1.92,(.553,.742,1),.427)
lighting(setA,'Лампа',tuple(radio+V((1.705,.86,1.672))),tuple(radio),80,1.05,(1,.237,.089),.624)
bulb(setA,'Циферблат',(.05,.245,.379),(1,.521,.147),.632,.077,rroot)
pull(setA,'RedMile.blend','rmTag',radio+V((.841,-.337,.036)),(.022,0,-.327),.403)
cc,card=pull(setA,'RedMile.blend','rmBlack',radio+V((-.844,-.196,.111)),(.063,.013,.333),.619)
f=Factory(setA,'Калибр',radio)
for j in range(8):
    a=.567+R(-.18,.216)
    cartridge(f,(.684+.173*j,.391-.039*j,.067),(sin(a),cos(a),0),scale=7.44)
f.finish(.0016)
wire(setA,'Шнур',[radio+V((-.42-.57*sin(i*.048),.39+.67*i/24,.059+.14*math.exp(-.32*i))) for i in range(82)],.023,'Обод')
strong=V((-164,1,6.18))
setB=grainstage('04    /    Касса',strong)
f=Factory(setB,'Заперто',strong)
for a in [-1,1]:
    f.cube('Панцирь',(a*.743,0,.298),.072,.932,.504)
    f.cube('Окисел',(0,.438*a,.292),1.48,.061,.521)
    for side in [-1,1]:f.cube('Графит',(.546*side,.458*a,.289),.073,.072,.534)
f.cube('Графит',(0,0,.048),1.574,.979,.096)
f.cube('Обод',(0,0,.203),1.45,.86,.247)
f.cube('Никель',(0,.486,.558),1.28,.049,.067)
f.cube('Графит',(0,-.488,.291),.757,.053,.205)
f.cube('Стоп',(0,-.52,.291),.693,.019,.158)
f.finish(.009)
lettering(setB,'К А С С А   /   07',strong+V((0,-.533,.291)),.537,'Полоса',orientation=(pi*.5,0,0))
hinge=pivot('Ось крышки',setB,None,strong+V((0,.46,.548)))
g=Factory(setB,'Крышка',parent=hinge)
g.cube('Стоп',(0,-.453,.112),1.602,.985,.201)
g.cube('Никель',(0,-.451,.026),1.613,.99,.039)
g.cube('Обод',(0,-.451,.005),1.461,.872,.048)
g.cube('Фанера',(0,-.451,-.015),1.368,.744,.019)
for x in (-.546,.546):
    g.cube('Графит',(x,-.463,.143),.085,1.002,.183)
    g.rod('Графит',(x-.086,.003,0),(x+.086,.003,0),.053,n=18)
    g.cube('Никель',(x,-.872,.224),.156,.161,.038)
for u in (-1,1):
    g.rod('Графит',(.257*u,-.416,.207),(.257*u,-.416,.346),.032)
    g.cube('Оцинковка',(.257*u,-.416,.24),.142,.124,.056)
g.rod('Обод',(-.257,-.416,.34),(.257,-.416,.34),.047,n=16)
g.finish(.008)
lettering(setB,'07',(0,-.49,-.038),.49,'Стоп',sizeY=.526,orientation=(pi,0,0),parent=hinge)
for k,a in [(400,0),(431,0),(435,.021),(452,-.879),(463,-1.967),(466,-1.887),(471,-1.932),(476,-1.925),(489,-1.925)]:
    hinge.rotation_euler.x=a;kv(hinge,'rotation_euler',k)
for j,x in enumerate((-.546,.546)):
    latch=pivot('Защёлка',setB,None,strong+V((x,-.522,.368)))
    f=Factory(setB,'Латунный замок',parent=latch)
    f.cube('Эмаль',(0,-.019,.119),.166,.064,.274)
    f.cube('Никель',(0,-.064,.099),.099,.037,.192)
    f.cube('Графит',(0,-.066,.211),.144,.037,.033)
    f.rod('Графит',(-.115,0,0),(.115,0,0),.03)
    f.finish(.005)
    for k,a in [(401,0),(414,0),(419,.724),(422,2.8),(425,2.44),(428,2.68)]:
        latch.rotation_euler.x=a;kv(latch,'rotation_euler',k+j*8)
f=Factory(setB,'Содержимое',strong)
for j in range(7):
    for k in range(2):
        x=.231+.061*j
        cartridge(f,(x,-.168+.361*k,.448),(0,1,0),scale=3.646)
        f.cube('Руда',(x,-.199+.361*k,.405),.059,.071,.122)
for k in range(5):
    for j in range(3):
        h=.417+.032*j
        x=-.528+.163*k;y=.287
        f.rod('Эмаль',(x,y,h-.025),(x,y,h),.078,n=24)
        f.rod('Руда',(x,y,h),(x,y,h+.002),.062,n=24)
        f.rod('Эмаль',(x,y,h+.002),(x,y,h+.005),.055,n=24)
    lettering(setB,'7',strong+V((x,y,h+.007)),.056,'Руда',sizeY=.078,d=.012,orientation=(0,0,.35-.23*k))
for k in range(3):
    f.cube('Никель',(-.621,.197*k-.229,.399),.148,.19,.118)
for j in range(13):
    f.rod('Эмаль',(-.499+j*.043,-.364,.414),(-.499+j*.043,-.364,.522),.018,n=8)
f.finish(.001)
pull(setB,'RedMile.blend','rmTag',strong+V((-.214,-.06,.459)),(.045,-.018,.213),.284)
q=Factory(setB,'Бумаги',strong)
for k in range(6):
    q.cube('Полоса',(-.25,-.097,.338+k*.019),.534,.461,.018,.076*k-.18)
q.finish(.002)
for k in range(11):
    q=Factory(setB,'Реестр',strong+V((-.251,-.097,.445)),.2)
    q.cube('Графит',(-.014,k*.03-.15,.0007),.436,.0024,.002)
    q.finish()
lettering(setB,'RM7',strong+V((-.415,-.292,.45)),.074,'Стоп',d=.011,orientation=(0,0,.217))
for pos,col,eng,rad in [((1.61,-.981,1.84),(1,.356,.093),101,.89),((-1.357,-1.42,2.124),(.504,.689,1),134,1.5),((.29,.635,1.616),(1,.711,.323),37,.749)]:
    lighting(setB,'Тайник',tuple(strong+V(pos)),tuple(strong+Z*.37),eng,rad,col,.736)
# End plate. Grained metal with a hand-authored tag, simple original mark and separate lights.
titles=V((226,14,7.5))
setC=collection('05    /    Титр')
patina('Тёмная пластина','25262a','0e1015',1.5,.75,.54,.37,(1,1.2,4))
patina('Белая краска','fff2cb','bcab8c',8.8,.51,.33,.26)
patina('Сигнальная краска','f03219','992514',5.6,.51,.38,.29)
s=Factory(setC,'Сталь',titles)
s.cube('Тёмная пластина',(0,.106,0),18,.138,12)
s.cube('Антрацит',(0,.05,5),25,28,.178)
for i in (-1,1):
    for x in (-3.5,3.5):
        s.rod('Руда',(x,.049,i*1.573),(x,-.008,i*1.573),.052,n=8)
        s.rod('Обод',(x,.029,i*1.573),(x,-.014,i*1.573),.021,n=8)
    for k in range(11):
        s.cube('Руда',(i*(3.54+.112*k),.028,-.12),.046,.03,6,Matrix.Rotation(.344,3,'Y'))
    s.cube('Руда',(.653,.039,i*.863),4.71,.043,.013)
s.finish(.002)
vertical=(pi/2,0,0)
def logo(word,x,z,w,h,key,space=1,tall=True):
    return lettering(setC,word,titles+V((x,-.065,z)),w,key,h,d=.019 if tall else .009,r=.0034 if tall else .003,orientation=vertical,bold=tall,spacing=space)
logo('КРАСНАЯ',-.238,.208,2.951,.884,'Белая краска')
logo('МИЛЯ',2.206,.207,1.64,.882,'Сигнальная краска')
logo('ФАНАТСКИЙ МОД ДЛЯ 7 DAYS TO DIE',.661,-.559,4.664,.144,'Полоса',1.201,False)
sub,medal=pull(setC,'RedMile.blend','rmTag',titles+V((-2.363,-.331,-.097)),(pi*.5,0,-.127),1.036)
for k in range(598,728,3):
    t=(k-601)/24
    pose(medal,titles+V((-2.366+.086*sin(t*2.8),-.343-.056*sin(t*1.9),-.101+.026*cos(5.6*t))),(pi*.49+.093*cos(2.9*t),-.158+.138*sin(t*2.8),-.188+.22*cos(t*1.91)),k)
lighting(setC,'Ключ',tuple(titles+V((-1.591,-3.169,2.586))),tuple(titles),292,3.684,(1,.838,.666),.63)
lighting(setC,'Кобальт',tuple(titles+V((3.01,-2.08,1.28))),tuple(titles),105,1.46,(.426,.64,1),.24)
beam=bulb(setC,'Движение света',titles+V((-4.5,-1.241,.146)),(1,.445,.163),110,.556)
for k,loc,power in [(605,(-5.11,-1.2,-.227),122),(625,(-1.63,-1.41,.173),84),(657,(2.88,-1.33,-.168),90),(691,(5.58,-.53,-.418),53),(720,(7.2,-.98,-1.047),0)]:
    move(beam,titles+V(loc),k);beam.data.energy=power;kv(beam.data,'energy',k)
spinning_air(fx,'Титр   /   Искры',121,titles+V((-.115,-3.133,-2.09)),2.85,-.288,1.93,609,717,'Искра',True,.0042)
