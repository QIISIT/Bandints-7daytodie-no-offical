"""Set up a packed, editable Blender wardrobe and render original materials."""
import bpy, math, sys, os, random
from pathlib import Path
from mathutils import Vector,Matrix,Euler
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
import gear
from gear import grid,tube,torus,dome,sin,cos,tau,pi
gear.make()
b=bpy
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
draft=os.environ.get('DRAFT','0')=='1'
fast=os.environ.get('FAST','0')=='1'
art=base.parent/'artist'
art.mkdir(exist_ok=True)
sc=b.context.scene
sc.name='Красная миля    /    мастерская'
sc.render.engine='CYCLES'
sc.render.resolution_x,sc.render.resolution_y=(1140,748) if draft else (2400,1560)
sc.render.resolution_percentage=100
sc.render.threads_mode='FIXED';sc.render.threads=10
sc.cycles.samples=8 if draft else 40
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.022 if draft else .009
sc.cycles.use_denoising=True
sc.cycles.max_bounces=5
sc.cycles.diffuse_bounces=3
sc.cycles.glossy_bounces=3
sc.cycles.sample_clamp_indirect=8
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8';sc.render.use_file_extension=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.17
sc.unit_settings.system='METRIC'
world=b.data.worlds.new('Студия   •   рассеянное небо')
world.use_nodes=True;sc.world=world
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.53,.66,.865,1);bg.inputs['Strength'].default_value=.22
mats={}
colors={'Pine':'58523a','Cinder':'413c37','Dune':'a99075','Badge':'872416','Kerchief':'a73e27','Mile':'9b3221','Brass':'d59a57','Leather':'483427','Soot':'251f1e','Steel':'85817b'}
names={'Pine':'01   Лес  •  рипстоп','Dune':'02   Песок  •  рипстоп','Cinder':'03   Зола  •  рипстоп','Mile':'04   Старая эмаль','Badge':'05   Шеврон  •  вышивка','Kerchief':'06   Платок  •  хлопок','Leather':'07   Вощёная кожа','Brass':'08   Латунь  •  жетон','Soot':'09   Подбой  •  уголь','Steel':'10   Окисленная сталь'}
def rgb(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def material(key):
    if key in mats:return mats[key]
    m=mats[key]=b.data.materials.new(names[key]);m.use_nodes=True;m.diffuse_color=rgb(colors[key])
    n=m.node_tree.nodes;link=m.node_tree.links.new
    tex={'Steel':'Brass','Soot':'Leather'}.get(key,key)
    family={'Dune':'Pine','Cinder':'Pine'}.get(tex,tex)
    def image(stem,x,y,title,col=False):
        p=base/'Materials'/(stem+'.png')
        tx=n.new('ShaderNodeTexImage')
        tx.image=b.data.images.load(str(p),check_existing=True);tx.location=(x,y)
        tx.image.colorspace_settings.name='sRGB' if col else 'Non-Color'
        tx.image.alpha_mode='CHANNEL_PACKED'
        tx.label=title;tx.name=stem;tx.width=255
        tx.extension='EXTEND'
        return tx
    pr=n.get('Principled BSDF');pr.location=(232,278);pr.width=270;pr.label=names[key]
    n.get('Material Output').location=(610,278)
    al=image(tex+'_C',-638,410,'01    /    Цвет ткани и износ',True)
    normal=image(family+'_N',-638,-246,'03    /    Микрорельеф  •  OpenGL')
    pbr=image(family+'_M',-638,83,'02    /    Металл, шероховатость, высота')
    mix=al.outputs['Color']
    if key in ('Steel','Soot'):
        shade=n.new('ShaderNodeMixRGB');shade.blend_type='MULTIPLY';shade.location=(-196,412)
        shade.inputs[0].default_value=1
        shade.inputs[2].default_value=(.34,.69,1.63,1) if key=='Steel' else (.17,.15,.15,1)
        link(mix,shade.inputs[1]);mix=shade.outputs[0]
    link(mix,pr.inputs['Base Color'])
    comp=n.new('ShaderNodeSeparateColor');comp.mode='RGB';comp.location=(-192,78)
    link(pbr.outputs['Color'],comp.inputs[0])
    link(comp.outputs[0],pr.inputs['Metallic']);link(comp.outputs[1],pr.inputs['Roughness'])
    nm=n.new('ShaderNodeNormalMap');nm.location=(-190,-237);nm.label='Касательное пространство'
    nm.inputs['Strength'].default_value=.82 if tex in ('Mile','Brass') else .76
    link(normal.outputs['Color'],nm.inputs['Color']);link(nm.outputs[0],pr.inputs['Normal'])
    if key in ('Pine','Cinder','Dune','Badge','Kerchief'):
        pr.inputs['Sheen Weight'].default_value=.053 if key!='Cinder' else .039
        pr.inputs['Sheen Roughness'].default_value=.68
        pr.inputs['Sheen Tint'].default_value=(.31,.23,.19,1)
    if tex=='Leather':pr.inputs['Specular IOR Level'].default_value=.23
    if tex=='Mile':
        pr.inputs['Coat Weight'].default_value=.079
        pr.inputs['Coat Roughness'].default_value=.43
        link(nm.outputs[0],pr.inputs['Coat Normal'])
    for node in n:node.select=False
    al.select=True;n.active=al
    return m
def simple(key,col,rough,metal,grain=0):
    m=mats[key]=b.data.materials.new(key);m.use_nodes=True;m.diffuse_color=rgb(col)
    n=m.node_tree.nodes;link=m.node_tree.links.new;pr=n.get('Principled BSDF')
    pr.inputs['Metallic'].default_value=metal;pr.inputs['Roughness'].default_value=rough;pr.inputs['Base Color'].default_value=rgb(col)
    if grain:
        co=n.new("ShaderNodeTexCoord");co.location=(-1040,112)
        for j in range(2):
            s=n.new("ShaderNodeTexNoise");s.location=(-800,315-j*406);link(co.outputs['Object'],s.inputs['Vector'])
            s.inputs['Scale'].default_value=(14,910)[j];s.inputs['Detail'].default_value=7;s.inputs['Roughness'].default_value=.75
            if not j:
                cr=n.new('ShaderNodeValToRGB');cr.location=(-535,302)
                ramp=cr.color_ramp
                ramp.elements[0].position=.284;ramp.elements[0].color=tuple(k*.16 for k in rgb(col)[:3])+(1,)
                ramp.elements[1].position=.657;ramp.elements[1].color=rgb(col)
                ramp.elements.new(.747).color=rgb('65402c') if metal>.4 else rgb('43382f')
                link(s.outputs[0],cr.inputs[0]);link(cr.outputs[0],pr.inputs['Base Color'])
            else:
                bump=n.new('ShaderNodeBump');bump.location=(-385,-118)
                bump.inputs['Strength'].default_value=grain;bump.inputs['Distance'].default_value=.00047
                link(s.outputs[0],bump.inputs['Height']);link(bump.outputs[0],pr.inputs['Normal'])
    return m
simple('01 / Верстак','3d3936',.65,.61,.58)
simple('02 / Баллистическая ткань','302c28',.94,.03,.88)
simple('03 / Проём','121116',.87,.09)
simple('04 / Нить','b39467',.86,.08,.32)
simple('05 / Студия','26272a',.95,.06,.20)
def collection(title,parent=None):
    c=b.data.collections.new(title);(parent or sc.collection).children.link(c)
    return c
def empty(name,c,loc=(0,0,0)):
    o=b.data.objects.new(name,None);c.objects.link(o);o.location=loc;o.empty_display_size=.017;o.empty_display_type='PLAIN_AXES'
    return o
def surface(p,c,root,flat=False,mat=None,source=False):
    mesh=b.data.meshes.new(p.title)
    verts=[(x,-y,z) if flat else (x,-z,-y) for x,y,z,u,v in p.verts]
    mesh.from_pydata(verts,[],[f[::-1] for f in p.faces])
    mesh.update()
    uv=mesh.uv_layers.new(name='RedMile')
    for loop in mesh.loops:uv.data[loop.index].uv=p.verts[loop.vertex_index][3:]
    for face in mesh.polygons:face.use_smooth=True
    mesh.materials.append(material(mat or p.surface))
    ob=b.data.objects.new(p.title,mesh);c.objects.link(ob);ob.parent=root
    if source:ob['RM_Surface']=p.surface
    return ob
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lighting(c,name,pos,target,pow,size,col,ratio=1):
    ld=b.data.lights.new(name,'AREA');ld.energy=pow;ld.shape='RECTANGLE'
    ld.size=size;ld.size_y=size*ratio;ld.color=col
    ob=b.data.objects.new(name,ld);c.objects.link(ob);ob.location=pos;aim(ob,target)
def camera(c,name,pos,to,width):
    data=b.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=width;data.clip_start=.035;data.clip_end=150
    ob=b.data.objects.new(name,data);c.objects.link(ob);ob.location=pos;aim(ob,to)
    data.passepartout_alpha=1;data.show_passepartout=True
    return ob
def box(c,name,pos,sz,mat,bevel=.001,angle=0):
    b.ops.mesh.primitive_cube_add(size=1,location=pos)
    o=b.context.active_object
    for k in list(o.users_collection):k.objects.unlink(o)
    c.objects.link(o);o.name=name;o.scale=sz
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.rotation_euler.z=angle
    if bevel:
        md=o.modifiers.new("Кромка",'BEVEL');md.width=bevel;md.segments=3
    o.data.materials.append(material(mat))
    return o
def group(name,c,panels,x,y,phi,z=.002,scale=1,rot=(0,0)):
    r=empty(name,c)
    r.rotation_euler=(rot[0],rot[1],phi);r.scale=(scale,)*3
    for p in panels:surface(p,c,r,True)
    mat=r.rotation_euler.to_matrix()
    pts=[mat@Vector((a,-b,d))*scale for p in panels for a,b,d,_,_ in p.verts]
    low=[min(v[i] for v in pts) for i in range(3)];high=[max(v[i] for v in pts) for i in range(3)]
    r.location=(x-(low[0]+high[0])/2,y-(low[1]+high[1])/2,z-low[2])
    return r
def bench_scene():
    c=collection("01     /     ВЕРСТАК")
    root=collection("Материалы и фурнитура",c)
    stage=collection("Свет  •  стол",c)
    rng=random.Random(771)
    box(stage,"Плита верстака",(0,0,-.023),(1.3,.96,.044),'01 / Верстак',.004)
    for j in range(-2,3):
        box(stage,"Стык",(j*.30,0,-.001),(.0014,.94,.001),'03 / Проём',0)
        for y in (-.18,.14):
            t=len(gear.pieces)
            dome('demo','Steel','Болт',(0,0,0),gear.frame(gear.ez),.0071,.0018,12,3)
            group('Болт',stage,gear.pieces[t:],j*.30-.012,y,0,.0002)
    for i in range(100):
        size=rng.uniform(.0007,.0025);angle=rng.uniform(0,pi)
        box(stage,'Окалина',(rng.uniform(-.34,.34),rng.uniform(-.21,.21),.00002),(size*.8,size*.45,size*.2),'Steel' if i%7==0 else '02 / Баллистическая ткань',0,angle)
    def modules(names):return [p for p in gear.pieces if p.module in names.split()]
    group('Дверца автомобиля',root,modules('Shell'),-.182,.049,.175,.001,.928,(.104,-.212))
    def sample(tex,name,x,y,r,size,seed,level):
        k=len(gear.pieces)
        def cloth(u,v):
            edge=max(0.,(abs(u-.5)-.439)*16.5,(abs(v-.5)-.439)*16.5)
            a=(u-.5)*size[0]+.0021*sin(v*8+seed)+.0013*edge*sin(v*87+u*41)
            d=(v-.5)*size[1]+.0018*cos(u*9)+.0014*edge*sin(u*159-v*81)
            z=.0035*sin(8*u+v*.68+seed)*sin(v*5+seed)+.0012*cos(15*v+u*4)
            z+=.0012*sin(12*u+4*v)+edge*.0015*cos(27*u-31*v)
            if tex=='Kerchief':z+=.007*sin(19*u+v*3)*sin(6*v+1)
            return a,d,z
        grid("demo",tex,name,47,40,cloth,lambda u,v:(u,1-v),double=True)
        for j in range(4):
            path=[lambda t:cloth(0,t),lambda t:cloth(1,t),lambda t:cloth(t,0),lambda t:cloth(t,1)][j]
            tube("demo",tex,"Срез",path,.001,43,4)
            for i in range(21):
                u=rng.uniform(.02,.98);angle=rng.uniform(-.84,.84)
                d=rng.uniform(.003,.014);a,b,z=path(u)
                sign=1 if j%2 else -1
                def frayed(t):
                    dx=d*t*sign;dy=d*(sin(2*t)*.22+angle*t)
                    if j>1:dx,dy=dy,dx
                    return a+dx,b+dy,z-.002*t+.001*sin(5*t)
                tube("demo",tex if i%3 else '04 / Нить',"Бахрома",frayed,.00026,4,3)
        group(name,root,gear.pieces[k:],x,y,r,level)
    sample('Pine','Лес',.017,.106,.12,(.183,.174),1,.002)
    sample('Dune','Песок',.164,.106,-.16,(.174,.172),2,.009)
    sample('Kerchief','Платок',.241,.074,-.32,(.145,.230),8,.020)
    sample('Cinder','Зола',.188,-.129,.211,(.235,.147),7,.002)
    # Rolled leather and a brass buckle beside the stamped toll tokens.
    k=len(gear.pieces)
    def handle(u,v):
        return (.184*u,.041*v,.0034*sin(v*pi)+.002*cos(u*7)+.008*sin(pi*max(0,(.24-u)/.24)))
    grid('demo','Leather','Стропа',23,6,handle,double=True)
    gear.buckle('demo',(.032,.020,.012),gear.frame(gear.ez,(0,1,0)),.059)
    for i in range(5):
        x=.073+.019*i
        dome('demo','Soot','Пробой',(x,.021,.0047+.002*cos(7*x/.184)),gear.frame(gear.ez),.0031,.0005,9,2)
    group("Ремень",root,gear.pieces[k:],-.211,-.145,.27,.001)
    group('Плата за проезд',root,modules('Cash'),-.061,-.097,-.462,.001,1.00,(-.17,.215))
    group('Шеврон',root,modules('Mark'),.051,-.085,-.072,.012,1.58)
    # A second badge is intentionally absent; the embroidered mark is a single focal point.
    group('Плечевая повязка',root,modules('Tie Knot'),.215,-.125,.214,.016,.848,(.39,.11))
    lighting(stage,'Ключевой',(-.445,.332,.526),(0,0,.014),6.5,.284,(1,.858,.721),.72)
    lighting(stage,'Холодная кромка',(.38,.29,.29),(.06,0,.02),3.35,.18,(.70,.832,1),1.65)
    lighting(stage,'Тёплый блик',(-.054,-.435,.255),(-.047,0,.016),1.8,.317,(1,.68,.46),.52)
    lighting(stage,'Небо',(-.035,.05,.88),(0,0,0),2.5,.62,(.86,.93,1))
    return camera(stage,'01   •   Материалы',(.0,-.262,1.63),(0,.007,.014),.694)
bench=bench_scene()
sc.camera=bench
def render(name,cam):
    sc.camera=cam;sc.render.filepath=str(art/(name+('.draft' if draft else '')+'.png'))
    b.ops.render.render(write_still=True)
if fast:
    render('Materials',bench)
    sys.exit(0)
# Each outfit is mounted on a neutral form, separate from the furniture and lights.
# Source objects carry RM_Surface + parent mount tags for the optional exporter.
ward=collection('02     /     ВОСЕМЬ КОМПЛЕКТОВ')
title={'Runner':'Бегунья','Bruiser':'Вышибала','Lookout':'Дозорная','Breacher':'Штурмовик','Marksman':'Стрелок','Cashier':'Кассир','RoadCaptain':'Старший дозора','Sentry':'Часовая'}
cameras={}
def dress_form(role,c,parent,arms):
    light=gear.profiles[role][0] in ('Light','Medium')
    core=collection("Подставка    /    не экспортируется",c)
    def body(u,v):
        t=tau*(u-.5)
        rim=.53+.47*gear.cubic(v/.15)
        width=((.171 if light else .191)+.021*sin(v*5))*rim
        depth=((.157 if light else .168)+.007*sin(v*6))*rim
        return (width*sin(t),-.148+.465*v+.023*abs(sin(t))**2*(1-v)**5,(depth+.0037*sin(12*t+4*v))*cos(t)+.005)
    start=len(gear.pieces)
    grid('demo','02 / Баллистическая ткань','Манекен',48,22,body,double=True)
    for v in [0,.99]:
        tube('demo','Soot','Подгиб',lambda u:body(u,v),.006,48,6,guide=gear.ey)
    def collar(u,v):
        t=tau*(u-.5)
        return (.084*sin(t),-.143-.081*v,.028+.083*cos(t))
    grid('demo','02 / Баллистическая ткань','Горловина',38,4,collar,flip=True,double=True)
    def cap(u,v):
        t=tau*(u-.5)
        return (.084*v*sin(t),-.224,.028+.083*v*cos(t))
    grid('demo','Soot','Горловина / верх',38,4,cap,double=True)
    for v in [.945,1.0]:
        tube('demo','Steel','Кант стойки',lambda u:collar(u,v),.0018,38,5,guide=gear.ey)
    for p in gear.pieces[start:]:surface(p,core,parent)
    for arm in arms:
        def base_arm(u,v):
            t=tau*(u-.5)
            k=(.053 if light else .070)*(1-.22*v)*(.65+.35*gear.cubic(v/.24))
            return (k*sin(t),-.039+.372*v,k*cos(t))
        start=len(gear.pieces)
        grid('demo','02 / Баллистическая ткань','Манекен / рукав',32,13,base_arm,double=True)
        for v in [.89,.95]:
            tube('demo','Soot','Кант',lambda u:base_arm(u,v),.0033,32,5,guide=gear.ey)
        for p in gear.pieces[start:]:surface(p,core,arm)
def ensemble(role,xyz,yaw):
    sub=collection('Костюм   /   '+title[role],ward)
    mount=empty(title[role]+'   •   rm'+role,sub,xyz)
    mount.rotation_euler.z=yaw
    side=[]
    light=gear.profiles[role][0] in ('Light','Medium')
    for i,sideName in enumerate(('Левое плечо','Правое плечо','Грудь')):
        daughter=collection(sideName,sub)
        factor=1 if i==0 else -1
        anchor=empty(role+' | '+sideName,daughter)
        anchor.parent=mount
        if i<2:
            anchor.location=(factor*(.169 if light else .175),.012,.113)
            anchor.rotation_euler=(Matrix.Rotation(-factor*.18,4,'Y')@Matrix.Rotation(factor*.928,4,'Z')@Matrix.Rotation(.075,4,'X')).to_euler()
        anchor['RM_Role']='rm'+role;anchor['RM_Slot']=i
        side.append(anchor)
    for slot,part in gear.outfit(role):
        surface(part,side[slot].users_collection[0],side[slot],False,source=True)
    dress_form(role,sub,mount,side[:2])
    return mount
spaces={"Cashier":(3.,0,0,0),"Marksman":(3.82,.096,-.032,-.37),"Lookout":(2.18,.096,-.032,.37),
        "Runner":(1.23,0,0,.12),"RoadCaptain":(4.77,0,0,-.15),
        "Sentry":(5.71,0,0,.26),"Breacher":(6.68,0,0,-.30),"Bruiser":(7.67,0,0,.20)}
lights=collection("Стойки    /    свет и камеры",ward)
for role,(x,y,z,yaw) in spaces.items():
    ensemble(role,(x,y,z),yaw)
    cameras[role]=camera(lights,'Костюм    /    '+title[role],(x-.14,-1.67,.365),(x,y,-.041),.884)
# Dark back wall and pedestal edges suggest a field workshop.
box(lights,'Фон',(4.48,.60,.025),(8.6,.035,2.7),'05 / Студия',.009)
for i in range(6):
    box(lights,'Стык профиля',(1.20+i*1.39,.574,.02),(.004,.03,2.55),'03 / Проём')
for x in (1.08,3,5.1,7.31):
    lighting(lights,'Софтбокс',(x-.57,-.68,1.05),(x,0,.0),25.5,.716,(1,.851,.71),.8)
    lighting(lights,'Скользящий',(x+.61,.22,.791),(x,0,.026),18.0,.572,(.74,.844,1),.52)
    lighting(lights,'Ключ',(x-.58,-1.20,-.27),(x,0,0),10.5,.78,(1,.73,.539),.56)
    lighting(lights,'Заполнение',(x+.25,-1.69,.32),(x,0,0),14.75,.93,(.793,.935,1))
hero=camera(lights,'02   •   Три комплекта',(3,-2.59,.50),(3,0,-.063),2.43)
detail=camera(lights,'03   •   Кассир',(2.55,-1.671,.317),(2.98,0,-.057),.969)
if draft:
    sc.render.resolution_y=363
    render('Wardrobe',hero)
    sc.render.resolution_y=748
    render('Cashier',detail)
    sys.exit(0)
# Final stills and a self contained file. Selecting a frame changes the studio camera.
sc.render.resolution_y=774
render("Wardrobe",hero)
sc.render.resolution_y=1560
render("Cashier",detail)
sc.camera=bench
sc.frame_start=1;sc.frame_end=100
for no,(name,cam) in enumerate([("Материалы",bench),("Кассир",detail)]+[(title[r],cameras[r]) for r in ('Runner','Lookout','Breacher','Bruiser','Marksman','Sentry','RoadCaptain')]+[('Отряд',hero)]):
    mark=sc.timeline_markers.new(name,frame=no*10+1);mark.camera=cam
sc.frame_set(1)
sc.render.filepath='//RedMile-Render.png'
for ob in sc.objects:ob.select_set(False)
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=11
            space.overlay.show_overlays=False
            space.shading.color_type='TEXTURE'
            space.shading.light='STUDIO'
            space.shading.show_cavity=True
            space.shading.show_specular_highlight=True
            space.shading.type='MATERIAL'
            space.shading.use_scene_world=False
            space.shading.use_scene_lights=False
            space.shading.studiolight_rotate_z=.72
            space.shading.studiolight_background_alpha=0
            space.shading.studiolight_intensity=.89
            space.clip_start=.004
    for area in screen.areas:
        if area.type=='OUTLINER':area.spaces.active.show_restrict_column_render=True
tx=b.data.texts.new('01_Начни здесь.txt')
tx.write("""КРАСНАЯ МИЛЯ  /  МАСТЕРСКАЯ
Кадр 1 открывает верстак. Перейди к нужному кадру клавишами ↑ и ↓.
11   Кассир
21   Бегунья
31   Дозорная
41   Штурмовик
51   Вышибала
61   Стрелок
71   Часовая
81   Старший дозора
91   Отряд

В режиме камеры нажми Num 0 для свободного обзора. В Outliner раскрой коллекцию 02.
Каждая роль использует отдельно редактируемые объекты с развёрткой RedMile.
Тёмные манекены служат для показа. В игре снаряжение крепится к костям персонажа.
Для просмотра материала открой Shading, для росписи Texture Paint. Все PNG упакованы.
_C  цвет sRGB.  _N  касательные нормали OpenGL.  _M  R металл, G шероховатость, B высота, A гладкость.
У Dune и Cinder общие карты рельефа с Pine. У затемнённых кромок используются Leather и Brass.

Сохрани отдельную копию .blend и работай в ней. Повторный экспорт выполняется вручную.
Примени модификаторы. Оставь исходных родителей деталей и свойства RM_Role, RM_Slot, RM_Surface.
Из Object Mode открой текст 02_Экспорт.py и нажми Alt+P в редакторе текста.
Создастся новая папка с Gear рядом со сценой. Экспортирует геометрию, UV и полные PNG.
Замени Gear в своей копии 2-RedMile при выключенной игре. Сохрани исходную папку.
Сцена не запускает автоматически никаких скриптов.
""")
ex=b.data.texts.new('02_Экспорт.py');ex.write((base/'ExportKit.py').read_text());ex.use_module=False
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='TEXT_EDITOR':area.spaces.active.text=tx
b.ops.file.pack_all()
for i in b.data.images:
    if i.packed_file:i.filepath='//Materials/'+i.name
print("PACKED",len([i for i in b.data.images if i.packed_file]),"EXPORTABLE",len([o for o in sc.objects if 'RM_Surface' in o]),flush=True)
b.ops.wm.save_as_mainfile(filepath=str(art/'RedMile-Gear.blend'),compress=True)
