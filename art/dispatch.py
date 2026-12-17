"""Seven inventory objects and a small tabletop still. Blender 5.3, Cycles on CPU.
Run from the repository root with blender -b --factory-startup -P art/dispatch.py
"""
from pathlib import Path
template=(Path(__file__).resolve().parent/'studio.py').read_text()
exec(template.split('tag();card(False)')[0])
icons.mkdir(parents=True,exist_ok=True)
blue=surface('Брезент • лёд','0b779a',.02,.75,.65)
navy=surface('Брезент • тень','113949',.05,.82,.7)
white=surface('Небеленый хлопок','f0e8cd',.02,.8,.52)
aqua=surface('Кромка • лёд','87e5e5',.14,.56,.37)
ox=surface('Брезент • железо','a32117',.03,.79,.72)
road=surface('Разметка','e7a92e',.18,.61,.42)
def typeface(text,x,y,z,sz,mat):
    data=b.data.curves.new("Литеры",'FONT')
    data.body=text;data.align_x='CENTER';data.align_y='CENTER';data.size=sz
    data.extrude=.001;data.bevel_depth=.0006
    place(b.data.objects.new('Литеры',data),'Отметка',mat,(x,y,z))
def stamp(x,y,z,r):
    for k in (.97,.86):ring('Штамп',(x,y,z),r*k,.006,crimson)
    typeface('88,7',x,y,z+.002,r*.8,crimson)
    for side in (-1,1):
        segment('Линия печати',(x-.72*r,y+side*.34*r),(x+.72*r,y+side*.34*r),z,.011,crimson)
        for j in range(-2,3):disk('Растр',(x+j*.026,y+side*.55*r,z),.006,.002,crimson)
def envelope():
    begin('rmLetter','Письмо Рады',(0,1.24,.076),(11,-11,-9))
    box('Почтовая бумага',(0,-.06,0),(1.62,1,.047),paper,.019)
    poly('Открытый клапан',[(-.8,.427),(.8,.427),(.11,.91),(-.11,.91)],.009,.018,clay,.005)
    box('Вкладыш',(-.055,.211,.042),(1.28,1.009,.031),white,.011,(0,0,.055))
    for n in range(5):
        off=.55-.071*n
        x=-.57
        while x<.2:
            width=.045+.128*rng.random()
            line('Почерк',[(x+width*i/9,off+.062*(x+width*i/9)+rng.uniform(-.009,.011)+.01*m.sin(i*2),.06) for i in range(10)],.005,teal)
            x+=width+.035
    stamp(.36,.49,.065,.187)
    for sign in (-1,1):
        poly('Подгиб',[(sign*.804,-.54),(sign*.804,.414),(-sign*.266,-.214)],.084,.012,paper,.004)
    poly('Почтовый конверт',[(-.81,-.56),(.81,-.56),(.81,-.5),(.105,.013),(-.105,.013),(-.81,-.5)],.096,.018,paper,.006)
    for i in range(16):
        box('Авиапочта',(-.75+.10*i,-.481,.1),(.051,.089,.004),ox if i%2 else navy,.002,(0,0,-.36))
    for side in (-1,1):
        segment('Залом',(0,.068),(.796*side,-.489),.102,.007,clay)
    for i in range(14):
        a=2*m.pi*i/14
        disk('Сургуч',(-.028+.142*m.cos(a),-.158+.122*m.sin(a),.118),rng.uniform(.032,.067),.036,crimson,.008)
    disk('Контрольная пломба',(-.028,-.155,.141),.157,.052,ox,.012)
    ring('Ободок',(-.028,-.155,.169),.132,.012,red)
    typeface('R',-.028,-.155,.177,.225,road)
    sets['rmLetter'][1].scale=(1.27,)*3
def badge(second):
    mat,under=(blue,navy) if second else (ox,leather)
    begin('rmPledgeBreakers' if second else 'rmPledgeMile','Отбойники' if second else 'Красная миля',
        ((1 if second else -1)*2.14,1.24,.046),(9,16 if second else -16,12 if second else -14))
    for z,k,c in [(0,1.06,black),(.024,1,under),(.041,.938,mat)]:
        poly('Шеврон',[(x*k,y*k) for x,y in [(-.484,-.46),(-.484,.53),(-.342,.7),(.342,.7),(.484,.53),(.484,-.46),(0,-.736)]],z,.028,c,.014)
    for sign in (-1,1):
        for a,c in [((.415,.45),(.415,-.415)),((.418,-.418),(0,-.65)),((.41,.47),(.305,.602)),((.305,.602),(0,.602))]:
            f=Vector((a[0]*sign,a[1]));to=Vector((c[0]*sign,c[1]));count=max(1,int((to-f).length/.052))
            for i in range(count):
                segment('Стежок',f.lerp(to,i/count),f.lerp(to,(i+.63)/count),.054,.009,white)
        rivet(.286*sign,.479,.063,.036)
    if second:
        for path in [[(-.32,.312),(-.008,.312),(-.089,.111),(-.032,.123),(-.16,-.008),(-.32,-.008)],[(.32,.312),(.15,.312),(.031,.138),(.121,.151),(.044,-.008),(.32,-.008)]]:
            poly('Разрыв',path,.074,.019,white,.003)
        for side in (-1,1):
            for y in [.246,.069]:disk('Отверстия',(.24*side,y,.077),.021,.009,navy)
            for d in (.113,.263):segment('Отбойник',(.294*side,-d),(0,-d-.109),.066,.077,aqua,.019)
    else:
        skull(0,.129,.073,1.067,white,mat)
        for n in range(3):
            x=-.29+.11*n
            segment('Разметка',(x,-.27-.078*n),(x+.34,-.124-.079*n),.067,.055,road,.022)
    ring('Кольцо',(0,.697,.018),.105,.019,steel,(0,.55,0))
    box('Проушина',(0,.626,.049),(.118,.149,.042),leather,.015)
    rivet(0,.59,.079)
def tear():
    begin('rmRelease','Отказ от присяги',(-2.79,-.81,0),(12,-16,-10))
    crack=[(.022,.55),(-.1,.23),(-.039,.22),(-.094,.058),(.083,.099),(-.051,-.218),(.044,-.193),(-.06,-.558)]
    for side in (-1,1):
        d=side*.098
        path=[(.445*side+d,.55),(.445*side+d,-.55)]+[(x+d,y) for x,y in reversed(crack)]
        poly('Разорванное удостоверение',path,.05,.046,paper,.011)
        box('Окантовка',(.365*side+d,.0,.053),(.062,1,.007),ox if side==-1 else navy)
        for j in range(4):segment('Записи',(side*.281+d,.41-.08*j),(side*.112+d,.41-.08*j),.057,.012,txt)
        for j in range(3):segment('Записи',(side*.295+d,-.313-.067*j),(side*.14+d,-.313-.067*j),.057,.009,txt)
        disk('Обрыв троса',(.188*side+d,0,.077),.082,.045,steel,.011)
        ring('Трос',(.196*side+d,.0,.126),.106,.023,bronze,(.63,0,0))
def order(code,label,ix,c):
    begin(code,label,(-.945+ix*1.865,-.81,0),(14,-18,13-12*ix))
    box('Планшет',(0,0,0),(.89,1.21,.13),black,.048)
    box('Слои бумаги',(0,0,.078),(.81,1.104,.048),clay,.017)
    box('Парафиновая бумага',(0,0,.116),(.81,1.084,.033),paper,.011)
    for i in range(10):segment('Линовка',(-.36,-.465+i*.083),(.36,-.465+i*.083),.134,.004,clay)
    disk('Сигнальная вставка',(0,.004,.149),.34,.026,c,.005)
    ring('Кант',(0,.004,.163),.295,.008,white)
    if ix==0:
        for v in [-.1,.047]:
            for sign in [-1,1]:segment('Движение',(.182*sign,v-.024),(0,v+.113),.172,.061,white,.011)
    elif ix==1:
        for sign in [-1,1]:box('Стопор',(.082*sign,0,.17),(.092,.354,.016),white,.008)
    else:
        for sign in [-1,1]:segment('Отбой',(.136*sign,-.136),(-.136*sign,.136),.17,.073,white,.014)
    for x in [-.282,-.189,.124]:box('Риска',(x,-.421,.138),(.074,.013,.004),txt)
    for i in range(3):box('Номер',(.192+i*.059,-.421,.138),(.028,.063,.004),c)
    box('Зажим',(0,.503,.154),(.51,.127,.11),steel,.021)
    for x in (-.167,.167):rivet(x,.504,.216,.021)
    ring('Петля',(0,.599,.168),.104,.027,bronze)
envelope();badge(False);badge(True);tear()
order('rmFollow','За мной',0,teal);order('rmHold','Оборона',1,olive);order('rmDismiss','Отбой',2,crimson)
root=None;col=stage
exec("light('Софтбокс'"+template.split("light('Софтбокс'")[1].split("s.camera=artcam")[0])
for C,H in sets.values():C.hide_render=False
floor.hide_render=False
s.camera=artcam
artcam.location.y=.38;artcam.data.ortho_scale=8.8
s.render.film_transparent=False;s.render.image_settings.color_mode='RGB'
s.render.resolution_x=1640;s.render.resolution_y=980;s.cycles.samples=28
s.render.filepath='//Dispatch.png'
for ob in s.objects:ob.select_set(False)
for sc in b.data.screens:
    for area in sc.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
b.ops.wm.save_as_mainfile(filepath=str(art/'RedMile-Dispatch.blend'),compress=True)
render(art/'Dispatch.png')
