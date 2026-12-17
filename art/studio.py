"""Original Red Mile props and Cycles icon renders. Blender 5.3."""
import bpy as b, math as m, random, sys, os
from pathlib import Path
from mathutils import Vector, Euler
base=Path(__file__).resolve().parent
icons=base.parent/'build/2-RedMile/UIAtlases/ItemIconAtlas'
art=base.parent/'artist';art.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=36;s.cycles.use_denoising=True;s.cycles.max_bounces=5
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
s.render.film_transparent=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0.32
s.render.threads_mode='FIXED';s.render.threads=8
world=b.data.worlds.new('Рассеянный свет');s.world=world
world.use_nodes=True;w=world.node_tree.nodes.get('Background');w.inputs['Color'].default_value=(.52,.62,.8,1);w.inputs['Strength'].default_value=.55
rng=random.Random(42)
def color(h):
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
def surface(name,hex,metal=.1,rough=.44,wear=.0,emit=0):
    mat=b.data.materials.new(name)
    mat.use_nodes=True;nt=mat.node_tree;n=nt.nodes;link=nt.links.new
    pr=n.get('Principled BSDF');mat.diffuse_color=color(hex)
    pr.inputs['Metallic'].default_value=metal;pr.inputs['Roughness'].default_value=rough
    pr.inputs['Base Color'].default_value=color(hex)
    if emit:
        pr.inputs['Emission Color'].default_value=color(hex);pr.inputs['Emission Strength'].default_value=emit
    if wear:
        co=n.new('ShaderNodeTexCoord');co.location=(-1000,20)
        tx=n.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=12;tx.inputs['Detail'].default_value=6;tx.location=(-770,150);link(co.outputs['Object'],tx.inputs['Vector'])
        ramp=n.new('ShaderNodeValToRGB');ramp.location=(-510,160);ramp.label='Краска и потёртости'
        ramp.color_ramp.elements[0].position=.27;ramp.color_ramp.elements[0].color=tuple(c*.28 for c in color(hex)[:3])+(1,)
        ramp.color_ramp.elements[1].position=.6;ramp.color_ramp.elements[1].color=color(hex)
        if metal>.3:
            el=ramp.color_ramp.elements.new(.73);el.color=color('c5ae89')
        link(tx.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs['Color'],pr.inputs['Base Color'])
        fine=n.new('ShaderNodeTexNoise');fine.location=(-750,-220);fine.inputs['Scale'].default_value=132;fine.inputs['Detail'].default_value=2;link(co.outputs['Object'],fine.inputs['Vector'])
        bump=n.new('ShaderNodeBump');bump.location=(-325,-170);bump.inputs['Strength'].default_value=wear;bump.inputs['Distance'].default_value=.008;link(fine.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],pr.inputs['Normal'])
    return mat
steel=surface('Потёртая сталь','838582',.86,.33,.35)
tin=surface('Полированный край','ded1b1',.8,.3,.18)
red=surface('Эмаль • киноварь','de2512',.4,.36,.38)
black=surface('Графит','191c22',.42,.51,.42)
bronze=surface('Латунь','d8963d',.75,.32,.3)
ivory=surface('Краска • слоновая кость','fff2bd',.1,.5,.15)
txt=surface('Типографская краска','271c18',0,.75)
leather=surface('Вощёная кожа','633622',.08,.58,.65)
paper=surface('Крафт-бумага','debe81',.0,.72,.56)
clay=surface('Обожжённая кромка','a36636',0,.58,.56)
crimson=surface('Штамп','990e0a',.06,.48)
teal=surface('Синяя тушь','315962',0,.6)
olive=surface('Олива','4f5a3c',.5,.47,.36)
gold=surface('Золотая эмаль','feb128',.3,.45,.2)
fire=surface('Внешнее пламя','ff5710',0,.62,0,1.5)
flame=surface('Ядро огня','ffb51a',0,.46,0,2)
pale=surface('Жар','ffe486',0,.4,0,3)
slate=surface('Угольный фон','22282b',.15,.67,.42)
def collection(name):
    c=b.data.collections.new(name);s.collection.children.link(c);return c
stage=collection('00 • Студия');col=stage;root=None;sets={}
def place(o,name,mat,xyz,rot=(0,0,0),parent='default'):
    o.name=name
    if col not in list(o.users_collection):col.objects.link(o)
    for c in list(o.users_collection):
        if c!=col:c.objects.unlink(o)
    o.parent=root if parent=='default' else parent
    o.location=xyz;o.rotation_euler=rot
    if mat:o.data.materials.append(mat)
    return o
def empty(label,xyz,rot=(0,0,0)):
    o=b.data.objects.new(label,None);o.empty_display_type='PLAIN_AXES';o.empty_display_size=.06
    return place(o,label,None,xyz,rot)
def begin(name,ru,loc,angles):
    global col,root
    col=collection(name+' • '+ru);root=None
    root=empty(ru,loc,tuple(m.radians(x) for x in angles))
    sets[name]=(col,root)
def bevel(o,r):
    if r:
        mod=o.modifiers.new('Скругление','BEVEL');mod.width=r;mod.segments=3;mod.harden_normals=True
        try:o.modifiers.new('Нормали','WEIGHTED_NORMAL')
        except:pass
    return o
def box(name,xyz,size,mat,r=.0,rot=(0,0,0)):
    b.ops.mesh.primitive_cube_add(size=1)
    o=place(b.context.object,name,mat,xyz,rot)
    for v in o.data.vertices:
        v.co.x*=size[0];v.co.y*=size[1];v.co.z*=size[2]
    return bevel(o,r)
def disk(name,xyz,rad,h,mat,r=.0,rot=(0,0,0),verts=40):
    b.ops.mesh.primitive_cylinder_add(vertices=verts,radius=rad,depth=h)
    return bevel(place(b.context.object,name,mat,xyz,rot),r)
def ball(name,xyz,r,mat):
    b.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=12,radius=r)
    o=place(b.context.object,name,mat,xyz)
    for f in o.data.polygons:f.use_smooth=True
    return o
def ring(name,xyz,r,t,mat,rot=(0,0,0)):
    b.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=t,major_segments=56,minor_segments=12)
    o=place(b.context.object,name,mat,xyz,rot)
    for f in o.data.polygons:f.use_smooth=True
    return o
def poly(name,xy,z,thick,mat,r=0):
    verts=[(x,y,d) for d in (z-thick,z) for x,y in xy];N=len(xy)
    faces=[list(reversed(range(N))),list(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
    mesh=b.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    return bevel(place(b.data.objects.new(name,mesh),name,mat,(0,0,0)),r)
def line(name,pts,r,mat):
    d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3
    sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,xyz in zip(sp.points,pts):p.co=(*xyz,1)
    return place(b.data.objects.new(name,d),name,mat,(0,0,0))
def segment(name,a,c,z,thick,mat,h=.004):
    x,y=a;u,v=c
    return box(name,((x+u)/2,(y+v)/2,z),(m.hypot(u-x,v-y),thick,h),mat,0,(0,0,m.atan2(v-y,u-x)))
def logo(x,y,z,k,mat):
    # Broken road with a zigzag cut, shaped like the letter M.
    for path in [[(-.42,-.28),(-.26,.28),(-.115,.28),(.00,.065),(-.085,-.12),(-.188,.047),(-.265,-.28)],[(.02,-.195),(.21,.28),(.32,.28),(.446,-.28),(.275,-.28),(.213,-.025),(.105,-.28)]]:
        poly('Знак мили',[(x+a*k,y+c*k) for a,c in path],z,.009,mat,.002)
def skull(x,y,z,k,mat,base):
    def shape(pts,d,c):poly('Череп',[(x+a*k,y+h*k) for a,h in pts],z+d,.006,c,.001)
    shape([(-.24,.03),(-.21,-.085),(-.12,-.105),(-.12,-.22),(.11,-.22),(.12,-.105),(.21,-.085),(.24,.03),(.205,.18),(.115,.235),(-.115,.235),(-.205,.18)],0,mat)
    for sign in [-1,1]:
        shape([(sign*a,c) for a,c in [(.034,.035),(.193,.101),(.17,-.024),(.084,-.056),(.034,-.03)]],.005,base)
        box('Прорезь',(x+sign*.04*k,y-.19*k,z+.005),(.018*k,.082*k,.004),base)
    shape([(-.034,-.115),(.034,-.115),(0,-.055)],.006,base)
def rivet(x,y,z,r=.028):
    disk('Заклёпка',(x,y,z),r,.023,tin,.004)
    segment('Шлиц',(x-r*.6,y-r*.4),(x+r*.6,y+r*.4),z+.012,.008,black)
def tag():
    begin('rmTag','Жетон',(-2.33,1.20,.1),(10,-15,28))
    for w,h,z,depth,mat,cv in [(.516,.74,.045,.109,steel,.032),(.488,.712,.065,.044,tin,.015),(.448,.672,.076,.018,black,.006),(.414,.64,.084,.015,red,.004)]:
        t=.165;poly('Вырубка',[(-w,-h+t),(-w+t,-h),(w-t,-h),(w,-h+t),(w,h-t),(w-t,h),(-w+t,h),(-w,h-t)],z,depth,mat,cv)
    # Enamel, recessed counterbore, split ring and steel bead chain
    box('Полоса',(0,-.43,.092),(.811,.155,.013),black,.005)
    disk('Пуансон',(0,.472,.091),.091,.025,black,.005);ring('Люверс',(0,.472,.112),.089,.021,bronze)
    ring('Кольцо',(0,.68,.139),.205,.025,tin,(.27,1.00,0))
    pts=[]
    for i in range(34):
        t=i/33*m.pi*1.6
        p=(.545*m.sin(t-.75)+.163,.651+.37*m.cos(t-.75),-.037+.19*m.sin(1.2*t+.4))
        pts.append(p);ball('Шарик',p,.042,steel)
    line('Цепь',pts,.016,bronze)
    skull(0,.012,.099,1.23,ivory,black)
    for off in [-.24,-.12,0,.12,.24]:segment('Насечка',(off-.04,-.508),(off+.04,-.355),.102,.047,gold)
    for x in (-.313,.313):rivet(x,.453,.1,.033)
    for i in range(17):
        x=rng.uniform(-.385,.38);y=rng.uniform(-.6,.53)
        segment('Скол',(x,y),(x+.024,y+.057*rng.uniform(-1,1)),.094,.005,tin)
def card(isblack):
    global root
    begin('rmBlack' if isblack else 'rmCall','Чёрная частота' if isblack else 'Ложный вызов',(2.33 if isblack else 0,1.2,.15),(12,12 if isblack else -12, -19 if isblack else 17))
    box('Пачка',(-.035,-.04,-.04),(1.35,1.01,.088),leather if isblack else clay,.04,(0,0,.13))
    box('Основа',(0,0,.02),(1.43,1.05,.087),bronze if isblack else paper,.04)
    box('Трафарет',(0,0,.066),(1.38,1,.02),black if isblack else paper,.009)
    main=gold if isblack else crimson
    for yy in (-.414,.414):box('Рамка',(0,yy,.08),(1.32,.032,.008),main)
    for xx in (-.637,.637):box('Рамка',(xx,0,.08),(.029,.815,.008),main)
    if isblack:
        for zz in [-.39,.39]:
            segment('Молния',(zz-.041,-.25),(zz+.046,.015),.09,.065,red)
            segment('Молния',(zz-.05,-.015),(zz+.046,.015),.09,.06,red)
            segment('Молния',(zz-.05,-.015),(zz+.028,.2),.09,.065,red)
        skull(0,-.083,.093,1.0,gold,black)
        poly('Корона',[(-.206,.188),(.206,.188),(.245,.327),(.088,.252),(0,.367),(-.095,.252),(-.245,.327)],.1,.011,red,.002)
    else:
        disk('Сургуч',(-.24,0,.092),.341,.026,crimson,.008);ring('Печать',(-.24,0,.106),.306,.011,red)
        logo(-.24,.01,.123,.527,ivory)
        for i in range(7):
            length=rng.uniform(.25,.44);box('Код',(.137+length/2,.226-i*.076,.081),(length,.023 if i else .058,.006),txt)
        for i in range(8):box('Метка',(-.55+i*.035,.359,.081),(.016,.063,.006),txt)
    for x in (-.59,.59):
        for y in (-.37,.37):rivet(x,y,.09,.024)
    for i in range(4):box('Контакты',(.265+.08*i,-.48,.08),(.05,.076,.016),bronze,.005)
def case():
    begin('rmCache','Касса',(-2.33,-1.18,.58),(-31,26,-10))
    box('Стальной ящик',(0,0,0),(1.45,.89,.81),black,.057)
    box('Борт',(0,-.07,.01),(1.49,.65,.825),olive,.04)
    box('Крышка',(0,.333,.0),(1.54,.218,.88),red,.037)
    box('Окантовка',(0,.219,0),(1.51,.032,.88),bronze,.009)
    box('Днище',(0,-.404,0),(1.53,.09,.876),steel,.021)
    for x in (-.53,.53):
        box('Ремень',(x,.003,.0),(.155,.923,.91),black,.023)
        box('Замок',(x,.173,.464),(.2,.25,.045),bronze,.018)
        box('Защёлка',(x,.198,.494),(.112,.174,.028),steel,.012)
        rivet(x,-.304,.45,.036)
        box('Основание ручки',(x*.674,.477,0),(.15,.091,.147),bronze,.016)
        box('Опора',(x*.67,.55,0),(.091,.204,.075),black,.017)
    box('Ручка',(0,.645,0),(.79,.1,.134),black,.035)
    box('Щиток',(0,-.071,.443),(.73,.45,.044),red,.027)
    logo(0,-.075,.476,.68,ivory)
    for y in (-.25,-.12,.01):box('Тиснение',(.748,y,0),(.034,.057,.52),steel,.013)
    for x in (-.33,.33):
        for y in (.097,-.235):rivet(x,y,.463,.021)
def chart():
    begin('rmMap','Карта лагеря',(0,-1.18,.08),(16,-6,-12))
    box('Подложка',(.03,0,-.03),(1.44,1.12,.046),clay,.018,(0,0,.13))
    box('План',(0,0,.011),(1.47,1.145,.045),paper,.018)
    for i in range(9):box('Меридиан',(-.6+.15*i,0,.038),(.007,1.04,.004),clay)
    for i in range(7):box('Параллель',(0,-.45+.15*i,.039),(1.38,.007,.004),clay)
    line('Река',[(x,y,.042) for x,y in [(-.46,.53),(-.35,.32),(-.375,.18),(-.18,.11),(-.2,-.02),(-.055,-.21),(-.17,-.4),(-.14,-.555)]],.028,teal)
    for x,y in [(-.54,-.3),(-.45,-.18),(-.37,-.23),(-.245,-.16),(-.133,-.1),(.02,-.08),(.12,.01),(.23,.045),(.24,.147)]:
        disk('Путь',(x,y,.063),.027,.019,txt)
    for side in [-1,1]:segment('Лагерь',(.36-side*.17,.24-.17),(.36+side*.17,.24+.17),.075,.056,red)
    ring('Цель',(.36,.24,.073),.247,.025,crimson)
    for i in range(3):
        x=-.57+i*.12;y=.29+.05*(i%2);poly('Лес',[(x-.068,y-.11),(x+.068,y-.11),(x,y+.093)],.062,.009,olive)
    for i in range(5):box('Легенда',(.314,-.224-i*.048,.055),(.39 if i<3 else .3,.017,.01),txt)
    disk('Компас',(-.56,-.319,.098),.204,.076,bronze,.01)
    disk('Циферблат',(-.56,-.319,.139),.17,.009,black)
    for i in range(12):
        t=m.tau*i/12
        segment('Шкала',(-.56+.123*m.cos(t),-.319+.123*m.sin(t)),(-.56+.154*m.cos(t),-.319+.154*m.sin(t)),.15,.014,ivory)
    poly('Север',[(-.614,-.31),(-.50,-.338),(-.495,-.185)],.157,.01,red)
    poly('Юг',[(-.614,-.31),(-.5,-.338),(-.632,-.448)],.157,.01,ivory)
    ball('Ось',(-.56,-.318,.157),.021,bronze)
def torch():
    begin('rmBeacon','Сигнальный огонь',(2.33,-1.18,.25),(5,-12,-24))
    vert=(m.pi/2,0,0)
    disk('Рукоять',(0,-.26,0),.097,1.27,leather,.021,vert,12)
    for i in range(8):
        disk('Оплётка',(0,-.8+i*.081,0),.115,.071,red if i in (3,4) else black,.011,(1.41,0,0),20)
    for y in (-.879,-.165,.08,.29):disk('Обруч',(0,y,0),.125,.05,bronze,.009,vert)
    disk('Стакан',(0,.235,0),.188,.424,steel,.019,vert,10)
    for y in (.054,.38):disk('Обод',(0,y,0),.223,.068,black,.009,vert,16)
    for i in range(7):
        angle=i*m.tau/7
        box('Скоба',(.181*m.cos(angle),.222,.181*m.sin(angle)),(.044,.32,.044),bronze,.01)
    for i in range(3):
        line('Хвост',[(0,-.017,-.025),(-.21,-.089-i*.044,-.065),(-.395,-.057-i*.052,-.049),(-.577,-.21-i*.039,-.04)],.04,red)
    # Sculpted flame tongues with a varying cross section
    def tongue(x,y,z,H,r,lean,mat):
        verts=[];faces=[];n=9
        for j,(t,v) in enumerate([(0,.68),(.18,1),(.44,.79),(.69,.41),(.86,.22),(1,.013)]):
            for i in range(n):
                ang=i*m.tau/n+t
                verts.append((x+lean*t+.053*m.sin(t*7)+v*r*m.cos(ang),y+t*H,z+v*r*.76*m.sin(ang)))
                if j:faces.append(((j-1)*n+i,j*n+i,j*n+(i+1)%n,(j-1)*n+(i+1)%n))
        mesh=b.data.meshes.new('Язык огня');mesh.from_pydata(verts,[],faces);mesh.update()
        place(b.data.objects.new('Язык огня',mesh), 'Язык огня',mat,(0,0,0))
    tongue(0,.386,-.06,.731,.25,-.145,fire)
    tongue(-.133,.386,0,.504,.173,-.188,fire)
    tongue(.133,.38,0,.476,.154,.069,fire)
    tongue(-.07,.38,.106,.561,.139,-.036,flame)
    tongue(.068,.375,.13,.42,.12,.088,flame)
    tongue(0,.386,.18,.336,.097,-.066,pale)
    for i in range(7):ball('Искра',(rng.choice([-1,1])*rng.uniform(.16,.305),rng.uniform(.82,1.155),rng.uniform(-.09,.11)),rng.uniform(.008,.024),flame)
def light(name,xyz,power,size,tint):
    d=b.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=tint
    ob=b.data.objects.new(name,d);stage.objects.link(ob);ob.location=xyz;ob.rotation_euler=(-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
def camera(name,location,width):
    d=b.data.cameras.new(name);o=b.data.objects.new(name,d);stage.objects.link(o)
    o.location=location;d.type='ORTHO';d.ortho_scale=width;d.clip_end=50
    return o
tag();card(False);card(True);case();chart();torch()
root=None;col=stage
light('Софтбокс',(-3,3.7,6),680,4.35,(1,.867,.7))
light('Блик', (4.4,1.7,2.5),470,3.15,(.73,.877,1))
light('Заполнение',(-1,-4.3,3.9),240,3.65,(1,.66,.46))
cam=camera('Иконки • 160 px',(0,0,10),2.2)
artcam=camera('Каталог',(0,0,10),7.12);s.camera=cam
floor=box('Подложка для витрины',(0,0,-.57),(12,10,.34),slate,.02)
floor.hide_render=True
s.render.resolution_x=s.render.resolution_y=160
def clean_icon(path):
    """Package only the PNG image and colour information. Keep IDAT unchanged."""
    import zlib
    original=path.read_bytes()
    if original[:8]!=bytes.fromhex('89504e470d0a1a0a'):
        raise ValueError('Expected Blender PNG output')
    pos=8
    out=bytearray(original[:8])
    while pos<len(original):
        size=int.from_bytes(original[pos:pos+4],'big')
        end=pos+12+size
        kind=original[pos+4:pos+8]
        if end>len(original) or zlib.crc32(original[pos+4:end-4])!=int.from_bytes(original[end-4:end],'big'):
            raise ValueError('Invalid PNG chunk')
        if kind in (b'IHDR',b'PLTE',b'IDAT',b'IEND',b'sRGB',b'gAMA',b'cHRM',b'tRNS',b'pHYs',b'sBIT'):
            out.extend(original[pos:end])
        pos=end
    if not out.endswith(b'IEND'+bytes.fromhex('ae426082')):
        raise ValueError('Incomplete PNG')
    if original!=out:
        path.write_bytes(out)
def render(p):
    s.render.filepath=str(p)
    b.ops.render.render(write_still=True)
    if Path(p).parent==icons:clean_icon(Path(p))
def center_asset(c):
    b.context.view_layer.update()
    pts=[o.matrix_world@Vector(x) for o in c.objects if o.type in ('MESH','CURVE') for x in o.bound_box]
    xx=[p.x for p in pts];yy=[p.y for p in pts]
    return (min(xx)+max(xx))/2,(min(yy)+max(yy))/2,max(max(xx)-min(xx),max(yy)-min(yy))*1.1
specs={}
for name,(c,handle) in sets.items():
    for C,H in sets.values():C.hide_render=C!=c
    x,y,scale=center_asset(c)
    specs[name]=(x,y,scale);cam.location=(x,y,10);cam.data.ortho_scale=scale
    print('ICON',name,specs[name],flush=True)
    render(icons/(name+'.png'))
for C,H in sets.values():C.hide_render=False
floor.hide_render=False
s.camera=artcam
s.render.film_transparent=False;s.render.image_settings.color_mode='RGB'
s.render.resolution_x=1480;s.render.resolution_y=990;s.cycles.samples=36
s.render.filepath='//RedMile-Preview.png'
s.render.use_file_extension=True
for ob in s.objects:ob.select_set(False)
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.region_3d.view_camera_zoom=9
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
for n,(x,y,scale) in specs.items():
    camera('Кадр • '+n,(x,y,10),scale)
s.render.filepath='//RedMile-Preview.png'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(art/'RedMile.blend'),compress=True)
render(art/'RedMile-Preview.png')
