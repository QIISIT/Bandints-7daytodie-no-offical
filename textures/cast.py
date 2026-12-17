"""Pose and light the original Red Mile squad in Blender. Editable parents carry joints."""
from pathlib import Path
base=Path(__file__).resolve().parent
exec(compile((base/'gallery.py').read_text().split('\ndef bench_scene():')[0],str(base/'gallery.py'),'exec'))
import people as P,props
from collections import defaultdict
names.update(P.blue)
colors.update(Iron='424447',Duck='464442',Amber='9D4B16',Rubber='171719',Smoke='142126')
oldmaterial=material
def material(key):
    if key in mats:return mats[key]
    if key not in ['Rubber','Smoke']:return oldmaterial(key)
    orig=oldmaterial('Duck' if key=='Rubber' else 'Amber')
    m=mats[key]=orig.copy();m.name=names[key];m.diffuse_color=rgb(colors[key])
    n=m.node_tree.nodes;link=m.node_tree.links.new;pr=n.get('Principled BSDF')
    tex=pr.inputs['Base Color'].links[0].from_socket
    shade=n.new('ShaderNodeMixRGB');shade.blend_type='MULTIPLY';shade.location=(-194,439)
    shade.inputs[0].default_value=1
    shade.inputs[2].default_value=(.078,.082,.094,1) if key=='Rubber' else (.029,.172,1.14,1)
    link(tex,shade.inputs[1]);link(shade.outputs[0],pr.inputs['Base Color'])
    return m
def gpu():
    try:
        p=b.context.preferences.addons['cycles'].preferences;p.refresh_devices()
        for flavor in ('OPTIX','CUDA','HIP','METAL'):
            if any(d.type==flavor for d in p.devices):
                p.compute_device_type=flavor
                for d in p.devices:d.use=d.type==flavor
                sc.cycles.device='GPU'
                if flavor=='OPTIX':sc.cycles.denoiser='OPTIX'
                print('GPU',flavor,flush=True);return
    except Exception as e:print('CPU',e,flush=True)
def join(parts):
    groups=defaultdict(list)
    for p in parts:groups[p.surface].append(p)
    for m,g in groups.items():
        mesh=gear.Panel('','',g[0].title+'  /  '+m)
        mesh.surface=m
        for p in g:
            n=len(mesh.verts);mesh.verts.extend(p.verts)
            mesh.faces.extend((a+n,d+n,c+n) for a,d,c in p.faces)
        yield mesh
def renderpanels(parent,parts,c,type_):
    for mesh in join(parts):
        o=surface(mesh,c,parent);o['RM_Category']=type_;o['RM_Material']=mesh.surface
V=Vector
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def across(dir,guide):return (guide-dir*dir.dot(guide)).normalized()
def limb(a,b,front):
    up=(a-b).normalized();back=-across(up,front)
    return Matrix((back.cross(up),back,up)).transposed()
def pivot(name,c,parent,loc,orient=None):
    o=empty(name,c,loc);o.parent=parent;o.empty_display_size=.032
    if orient is not None:o.rotation_euler=orient.to_euler() if isinstance(orient,Matrix) else orient
    return o
def prop(parent,func,c,*args):
    k=len(gear.pieces);func(*args);parts=gear.pieces[k:];del gear.pieces[k:]
    renderpanels(parent,parts,c,'Studio')
title={'Runner':'Бегунья','Bruiser':'Вышибала','Lookout':'Дозорная','Breacher':'Штурмовик','Marksman':'Стрелок','Cashier':'Кассир','RoadCaptain':'Старший дозора','Sentry':'Часовая'}
codes={'Cashier':'01','Runner':'02','Lookout':'03','Breacher':'04','Bruiser':'05','Marksman':'06','Sentry':'07','RoadCaptain':'08'}
settings={
 # grip x y z, weapon slope, yaw, feet spread, step, head tilt, gaze
 'Cashier':(-.122,-.317,1.086,-.318,-.211,.212,.078,.051,-.09),
 'Lookout':(-.083,-.296,1.136,-.271,-.219,.171,-.085,.001,.167),
 'Runner':(-.319,-.192,.997,0,0,.191,.092,-.046,-.258),
 'Bruiser':(-.318,-.174,1.071,0,0,.226,-.07,.056,.207),
 'Breacher':(-.125,-.304,1.204,-.467,-.185,.205,-.109,.127,-.165),
 'RoadCaptain':(-.148,-.32,1.163,-.182,-.164,.205,.096,.058,.142),
 'Marksman':(-.051,-.311,1.082,.847,-.222,.183,.09,.013,-.15),
 'Sentry':(-.139,-.313,1.156,-.332,-.20,.21,-.092,.07,.22)}
def character(role,parent):
    sub=collection(codes[role]+'   •   '+title[role]+'     /     rm'+role,parent)
    root=pivot('rm'+role,sub,None,(0,0,0));root['RM_Class']='rm'+role
    fitted=collection('Костюм',sub);layer=collection('Одежда и шлем',sub);armory=collection('Студийное оружие и кисти',sub);rig=collection('Суставы',sub)
    joints={}
    def make(name,loc,rot=None,parent=root):
        j=joints[name]=pivot(role+' / '+name,rig,parent,loc,rot)
        j['RM_Joint']=name;return j
    x,y,z,angle,yaw,spread,step,tilt,gaze=settings[role]
    height=.954;shoulder=1.441
    hips=make('Hips',(0,0,height))
    top=make('Spine3',(0,0,1.313))
    neck=make('Neck',(0,-.018,.169),(.066,0,0),top)
    head=make('Head',(0,-.013,.146),(-tilt+.02,gaze*.13,gaze),neck)
    for j,n in [(1,'Left'),(-1,'Right')]:
        foot=V((j*spread,-step*j,.094))
        thigh=V((j*.096,0,height-.015))
        knee=thigh.lerp(foot,.458)+V((.015*j,-.056,.004))
        front=V((.2*j,-1,0))
        make(n+'UpLeg',thigh,limb(thigh,knee,front))
        make(n+'Leg',knee,limb(knee,foot,front))
        make(n+'Foot',foot,(0,0,j*.20))
    melee=role in ('Runner','Bruiser')
    origin=V((x,y,z))
    if melee:
        mat=Euler((.24,-.28,.31) if role=='Runner' else (.41,-.18,-.21)).to_matrix()
    else:
        u=V((cos(angle)*cos(yaw),cos(angle)*sin(yaw),sin(angle))).normalized()
        bck=Z.cross(u).normalized();mat=Matrix((u,bck,u.cross(bck))).transposed()
    gun=make('Prop',origin,mat)
    if melee:prop(gun,props.melee,armory,role)
    else:prop(gun,props.firearm,armory,role)
    for j,n in [(1,'Left'),(-1,'Right')]:
        shoulderPt=V((j*.167,0,shoulder))
        if j==-1 or not melee:
            if j==-1:
                local=V((0,0,0));rot=Euler((0,0,0)).to_matrix()
            else:
                d=.25 if role=='Lookout' else .305 if role=='Cashier' else .317
                local=V((d,-.009,.081));rot=Euler((.08,-1.53,0)).to_matrix()
            hand=make(n+'Hand',local,rot,gun)
            grip=origin+mat@local
        else:
            grip=V((.292,-.108,.914 if role=='Runner' else .956))
            hand=make(n+'Hand',grip,(-.05,.97,.34))
        prop(hand,props.glove,armory,n,melee,melee and j==1)
        direction=(grip-shoulderPt);distance=direction.length;direction.normalize()
        length=.281;low=.328
        project=max(0,min(length,(length*length+distance**2-low*low)/(2*distance)))
        heightIK=(max(.0005,length**2-project**2))**.5
        side=across(direction,V((.78*j,.38,-.95)))
        elbow=shoulderPt+direction*project+side*heightIK
        wrist=grip.lerp(elbow,.16)
        uarm=make(n+'Arm',shoulderPt,limb(shoulderPt,elbow,V((j,-.47,.33))))
        farm=make(n+'ForeArm',elbow,limb(elbow,wrist,V((.62*j,-1,.33))))
        farm.scale.z=(wrist-elbow).length/.27
        middle=wrist.lerp(grip,.62)
        cuff=make(n+'Wrist',wrist,limb(elbow,grip,V((j,-.2,.55))))
        def handoff(): P.ball('Prop','Soot','Крага',(0,.012,0),(.043,.054,.042),n=15,h=9,softness=.76,tex=P.wear)
        prop(cuff,handoff,armory)
    k=len(gear.pieces);parts=P.body(role);del gear.pieces[k:]
    for joint,o in joints.items():
        renderpanels(o,[p for p in parts if p.module==joint],layer,'Body')
    groups=defaultdict(list)
    for i,p in gear.outfit(role):groups[i].append(p)
    for i,pp in groups.items():renderpanels(joints[P.bones[i]],pp,fitted,'Kit')
    return sub,root,joints
def place_instance(c,sub,role,loc,yaw=0):
    obj=pivot('Показ   /   '+title[role],c,None,loc,(0,0,yaw))
    obj.instance_type='COLLECTION';obj.instance_collection=sub
    return obj
def lights(c,x,y,width=3):
    lighting(c,'Слева  /  песок',(x-1.43,y-1.06,3.20),(x,y,1.19),128,1.45,(1,.75,.54),.74)
    lighting(c,'Справа  /  сталь',(x+1.51,y+.67,2.35),(x,y,1.13),163,1.42,(.58,.77,1),.38)
    lighting(c,'Подсветка  /  закат',(x-.99,y+.88,1.91),(x,y,1.16),78,.66,(1,.48,.225),1.44)
    lighting(c,'Карта бликов',(x+.53,y-2.35,2.21),(x,y,1.22),67,1.38,(.866,.905,1),.35)
    lighting(c,'Низ',(x-.26,y-1.88,.34),(x,y,.93),21,1.04,(.83,.83,1),.45)
def exposure(name,cam,w,h,samples):
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=samples
    sc.camera=cam;sc.render.filepath=str(art/(name+'.png'));b.ops.render.render(write_still=True)
    print('FRAME',name,flush=True)
def backdrop(c,x,y,w):
    box(c,'Чернёная сталь',(x,y+1.42,1.44),(w,.044,4.30),'05 / Студия')
    box(c,'Пол',(x,y-.43,-.031),(w,4.67,.052),'01 / Верстак')
    for i in range(int(w*1.6)):
        box(c,'Стык листов',(x-w*.5+.625*i,y+1.39,1.44),(.007,.026,4.3),'03 / Проём')
def group_scene():
    sub=collection('Групповой портрет')
    for r,x,y,a in [('Cashier',0,0,-.035),('Runner',-.812,.22,.295),('Marksman',.826,.316,-.316)]:
        place_instance(sub,cast[r][0],r,(x,y,0),a)
    lights(sub,0,0);backdrop(sub,0,0,5.6)
    wide=camera(sub,'Отряд',(0,-5.86,1.38),(0,0,.923),3.13)
    portrait=camera(sub,'Трое',(.04,-5.6,1.477),(.016,.0,1.297),2.814)
    boss=camera(sub,'Кассир  /  детали',(.366,-2.3,1.748),(.006,0,1.493),.986)
    return wide,portrait,boss
def roster(source,roles):
    for i,r in enumerate(roles):
        cast[r]=character(r,source)
        print('ROLE',r,len(sc.objects),flush=True)
cast={}
order=list(codes)
if __name__=='__main__' and not os.environ.get('LIBONLY'):
    gpu();sc.render.use_persistent_data=True
    sc.view_settings.exposure=.0
    sc.name='Красная миля    /    Банда'
    source=collection('ПЕРСОНАЖИ')
    test=os.getenv('TEST','1')=='1'
    roster(source,['Cashier','Runner','Marksman'] if test else order)
    # Nested collections are instanced; source objects have their own editing area.
    sc.collection.children.unlink(source)
    wide,portrait,boss=group_scene()
    if test:
        exposure('Trio-test',portrait,1240,670,12)
        exposure('Leader-test',boss,960,778,12)
        exposure('Group-test',wide,1210,822,9)
    else:
        exec((base/'stage_cast.py').read_text())
