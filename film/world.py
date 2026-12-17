"""High voltage lines, a working searchlight and a rainstorm over gate seven."""
def make_gate():
    c=collection('01    /    ЛИВЕНЬ')
    fort=collection('Касса №7',c)
    _,flags,_,lamps,_=fort_scene(fort,2,True,True)
    # The sentry turns toward the clank at the gate. Feet stay planted.
    for role,x,y,yaw in [('Breacher',-.648,-8.989,.25),('Marksman',.833,-7.189,-.26)]:
        _,guard,j=character(role,fort)
        guard.location=(x,y,.012);guard.rotation_euler.z=yaw
        for f in range(-2,67,2):
            u=ease(17,41,f) if role=='Breacher' else ease(29,62,f)
            pose(j['Head'],(-.015,-.018,.138),(.021+.062*sin(f*.112),-.07+.08*u,.32-.66*u if x<0 else -.15+.68*u),f)
            pose(j['Spine3'],(.004*sin(f*.11),-.015,1.312+.005*sin(f*.12)),(.024,-.023,.052-.085*u),f)
    for j,flag in enumerate(flags):
        flag.shape_key_add(name='Покой')
        for i in range(3):
            shape=flag.shape_key_add(name='Ветер %d'%(i+1))
            for p in shape.data:
                x,y,z=p.co
                u=min(1,abs(z))
                p.co.x+=(.136+.03*cos(8*z+i*2))*u*u
                p.co.y-=(.053+.104*sin(x*10+z*6+i*tau/3))*u
                p.co.z+=u*u*(.107+.061*sin(10*x+z*7+i*tau/3))
            for f in range(-3,68,3):
                shape.value=.45+.44*cos(f*.317+i*tau/3+j*.412)
                kv(shape,'value',f)

    # A thin volume catches the searchlight sweep.
    tower=Bench(c,'Козырёк')
    for side in [-1,1]:
        x=side*3.31
        tower.rod('Графит',(x,-9.094,0.0),(x,-9.094,6.71),.061)
        tower.rod('Графит',(x,-9.094,6.48),(x,-9.714,6.48),.037)
        tower.rod('Стоп',(x,-9.094,6.39),(x,-9.094,6.71),.067)
        tower.rod('Светодиод',(x,-9.094,6.71),(x,-9.094,6.843),.065)
        origin=(x,-9.714,6.39)
        pivot1=script(c,None,'Прожектор',origin)
        lamp=Bench(c,'Оптика',parent=pivot1)
        lamp.rod('Матовая сталь',(0,0,-.19),(0,0,.21),.176,.112,24)
        lamp.disk('Никель',0,0,-.217,.192,.062)
        lamp.disk('Ртуть',0,0,-.228,.166,.017)
        for y in (-.07,.07):
            lamp.cube('Графит',(0,y,-.23),.29,.009,.011)
        lamp.finish(.002)
        spot(c,pivot1,'Поиск',(0,0,-.26),(0,0,-1),2600,.452,(.47,.76,1),.061)
        for f in range(-1,64,2):
            dest=(4.35*cos(.043*f+.62)*side,-14.92,.19+.72*sin(f*.047+side))
            pose(pivot1,origin,(V(dest)-V(origin)).to_track_quat('-Z','Y').to_matrix(),f)
    for x in (-1.28,0,1.28):
        tower.rod('Дюраль',(x,-9.39,4.187),(x,-9.987,4.187),.025)
        tower.cube('Графит',(x,-9.965,4.15),.478,.138,.132)
        tower.cube('Фонарь',(x,-9.958,4.077),.402,.089,.021)
        light(c,None,'Вывеска',(x,-10.035,4.053),(x,-9.69,3.47),13,.557,.114,(1,.66,.37))
    tower.finish(.004)
    # Rain-darkened approach below the raised timber deck.
    seed=rand.getstate()
    asphalt=patina('Мокрая дорога','252b33','090b10',1.3,.227,.14,.268)
    for node in asphalt.node_tree.nodes:
        if node.type=='BUMP':node.inputs['Distance'].default_value=.0014
    road=Bench(c,'Подъездная дорога')
    road.cube('Мокрая дорога',(0,-12,-.482),61,44,.69)
    road.cube('Графит',(0,-9.617,-.106),3.32,.282,.176)
    for side in (-1,1):
        for k in range(10):
            x,y=side*1.81,-10.58-k*1.821
            road.cube('Полоса',(x,y,-.134),.084,1.181,.011)
        for k in range(13):
            x=side*(2.351+k*.648)
            road.cube('Эмаль' if k%2 else 'Графит',(x,-9.963,-.06),.638,.222,.15)
        for k in range(4):
            x=side*(3.277+k*2.195)
            y=-10.98+R(-.051,.051)
            road.cube('Пепел',(x,y,.099),2.17,.578,.449)
            road.cube('Пепел',(x,y,.389),2.113,.312,.337)
            road.cube('Графит',(x,y-.17,.385),2.079,.042,.271)
            for u in range(7):
                road.cube('Эмаль',(x-.867+u*.289,y-.197,.382),.129,.017,.29,turn(-.448*side))
            for u in (-1,1):
                road.cube('Сигнал',(x+.924*u,y-.169,.53),.119,.045,.043)
        for k in range(141):
            x,y=side*R(1.948,10.564),R(-10.472,-9.564)
            r=R(.043,.162)
            road.stone('Шоссе',(x,y,-.128),(r,r*.53,r*.412),.62,.19,5,4,R(-pi,pi))
    road.finish(.004)
    rand.setstate(seed)
    # Power lines in the foreground for parallax.
    wirework=Bench(c,'Старая линия')
    for x,y,h in [(-4.1,-14.81,6.67),(4.95,-13.72,7.13)]:
        wirework.rod('Стволы',(x,y,-2.4),(x+.18,y,h),.141,.108,18)
        for z in [h-.37,h-.72]:
            wirework.cube('Доска',(x+.18,y,z),1.45,.154,.132)
            for i in (-.5,0,.5):
                wirework.rod('Никель',(x+.17+i,y,z+.06),(x+.17+i,y,z+.183),.032)
    for j in range(4):
        a=V((-3.92+(.5-(j//2)),-14.81,6.47-(j%2)*.35))
        q=V((5.13+(.5-(j//2)),-13.72,6.93-(j%2)*.35))
        tube(c,None,'Кабель',[a.lerp(q,i/56)-Z*(.87+.209*j)*sin(i*pi/56) for i in range(57)],'Шнур',.013+j*.002,smooth=False)
    for j in (-1,1):
        x=j*4.01
        wirework.cube('Панцирь',(x,-9.569,2.45),.396,.186,.93)
        for z in (2.28,2.476,2.672):
            wirework.rod('Графит',(x,-9.668,z),(x,-9.742,z),.086,n=16)
            wirework.rod('Сигнал',(x,-9.731,z),(x,-9.763,z),.061,n=16)
        wirework.rod('Графит',(x+.997*j,-9.401,2.638),(x+.997*j,-9.401,5.596),.055,n=12)
        wirework.cube('Графит',(x+.997*j,-9.486,5.359),.583,.128,.085)
        for n in range(3):
            insulator_x=x+j*(1.12-n*.16)
            wirework.rod('Никель',(insulator_x,-9.53,5.332),(insulator_x,-9.53,5.484),.036,n=10)
            tube(c,None,'Провод',[(x+j*(.122-n*.112),-9.544,2.94),(x+j*(.127-n*.119),-9.662,3.38),(x+j*(.78-n*.121),-9.656,4.05),(x+j*(1.12-n*.16),-9.53,5.45)],'Шнур',.013)
    wirework.finish(.003)

    # Different velocities and lengths for front and distant rain. This is
    # animated geometry with real shutter blur, not a screen-space overlay.
    for layer in range(4):
        rain=Bench(c,'Ливень %d'%(layer+1))
        speed=R(7.8,11.47)
        delta=V((.087+.023*layer,.016,-1))
        for n in range(3854):
            p=V((R(-10.4,8.61)-2,R(-18.38,-9.56),R(-2.5,40.0)))
            rain.rod('Блик',p,p+delta*R(.043,.121),R(.0011,.0027),.00064,3)
        for o in rain.finish():
            o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
            for f in range(-2,66,2):
                move(o,delta*(f*speed/24),f)
    fog=mats['Дождь']=b.data.materials.new('Дождь')
    fog.use_nodes=True
    tree=fog.node_tree
    tree.nodes.remove(tree.nodes['Principled BSDF'])
    node=tree.nodes.new('ShaderNodeVolumeScatter')
    node.inputs['Color'].default_value=(.54,.77,1,1)
    node.inputs['Density'].default_value=.020
    node.inputs['Anisotropy'].default_value=.46
    tree.links.new(node.outputs['Volume'],tree.nodes['Material Output'].inputs['Volume'])
    weather=Bench(c,'Влажный воздух')
    weather.cube('Дождь',(0,-10.28,5),33,12,17)
    weather.finish()

    light(c,None,'Небо перед грозой',(-4.64,-11.53,11.56),(0,-9,3),883,15,10,(.36,.59,1))
    light(c,None,'Ворота',(2.1,-13.16,4.1),(0,-9.,3.5),247,8,4,(.23,.54,.89))
    light(c,None,'Сигнализация',(-3.92,-10.378,2.064),(-2.12,-8.72,2.3),156,1.36,1.1,(1,.089,.024))
    light(c,None,'Сигнализация',(3.84,-10.051,3.301),(1.741,-9.,2.01),136,1.31,1.1,(1,.147,.035))
    light(c,None,'Внутри',(-.18,-6.76,2.69),(.421,-9,.41),343,2.21,1.43,(1,.368,.092))
    bulb(c,'Караульная комната',(-.76,-7.87,2.41),(1,.314,.067),163,.46)
    flash=light(c,None,'Зарница',(5,-5,14),(0,-10,3),0,11,9,(.61,.87,1))
    active([(1,0),(26,0),(36,388),(39,4928),(45,1322),(55,0)],flash)
    for i,l in enumerate(lamps):
        if l.data.color[1]>.19:continue
        w=l.data.energy
        for f in range(0,66,3):
            l.data.energy=w*(1.62+.92*sin(f*.227+i))
            kv(l.data,'energy',f)
make_gate()
