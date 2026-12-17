"""Reusable Blender setup for the outpost dioramas and title sequence."""
import sys,os,math,random
from pathlib import Path
film=Path(__file__).resolve().parent
assets=film.parent/'textures'
os.environ['LIBONLY']='1'
__file__=str(assets/'cast.py')
exec(compile((assets/'cast.py').read_text(),__file__,'exec'))
gpu()
sc.render.use_persistent_data=True
sc.cycles.max_bounces=4
sc.cycles.glossy_bounces=2
sc.cycles.diffuse_bounces=2
sc.cycles.transparent_max_bounces=3
sc.cycles.sample_clamp_indirect=5
sc.cycles.samples=12
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.034
sc.render.resolution_x=1280
sc.render.resolution_y=720
sc.render.fps=24
sc.render.fps_base=1
sc.view_settings.exposure=0
sc.view_settings.look='AgX - Medium High Contrast'
sc.world.color=(.145,.167,.276)
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.compression=21
sc.render.resolution_percentage=100
sc.render.film_transparent=False
rand=random.Random(2434)
R=rand.uniform
rot=lambda a: Matrix.Rotation(a,3,'Z')
matI=Matrix.Identity(3)
def mapimage(key,folder):
    m=mats[key]=b.data.materials.new(key)
    m.use_nodes=True;n=m.node_tree.nodes;link=m.node_tree.links.new;bs=n['Principled BSDF']
    bs.location=(250,180);n['Material Output'].location=(585,180)
    for i,suffix in enumerate(('C','N','M')):
        src=n.new('ShaderNodeTexImage');src.location=(-670,441-i*322)
        src.image=b.data.images.load(str(folder/(key+'_'+suffix+'.png')),check_existing=True)
        src.image.colorspace_settings.name='sRGB' if suffix=='C' else 'Non-Color'
        src.image.alpha_mode='CHANNEL_PACKED'
        if i==0:link(src.outputs[0],bs.inputs['Base Color'])
        elif i==1:
            norm=n.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.82;norm.location=(-168,-21)
            link(src.outputs[0],norm.inputs['Color']);link(norm.outputs[0],bs.inputs['Normal'])
        else:
            channels=n.new('ShaderNodeSeparateColor');channels.location=(-338,230)
            link(src.outputs[0],channels.inputs[0]);link(channels.outputs[0],bs.inputs['Metallic']);link(channels.outputs[1],bs.inputs['Roughness'])
    return m
mapimage('Signs',base/'Wayfinding')
material('Badge')
def glow(key,color,strength):
    m=simple(key,color,.52,.1)
    pr=m.node_tree.nodes['Principled BSDF']
    pr.inputs['Emission Color'].default_value=rgb(color);pr.inputs['Emission Strength'].default_value=strength
    return m
for args in [('Сигнал','ff2b0f',12.),('Фонарь','ffbc59',10.),('Горение','ff5011',6.),('Запал','ffda8a',36.),('Свет','ffe6a8',280.),('Искра','ff860d',11.),('Шкала','ffc276',1.7),('Спектр','85e3ea',2.3)]:
    glow(*args)
def patina(key,col,tint,scale,rough,metal,rug=.33,stretch=None):
    m=simple(key,col,rough,metal)
    n=m.node_tree.nodes;l=m.node_tree.links.new;bs=n.get('Principled BSDF')
    n.get('Material Output').location=(496,180);bs.location=(188,177)
    co=n.new('ShaderNodeTexCoord');co.location=(-1340,155)
    uv=co.outputs['Object']
    if stretch:
        v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=stretch;v.location=(-1150,180)
        l(uv,v.inputs[0]);uv=v.outputs[0]
    fields=[]
    for j,f in enumerate((scale,105)):
        tx=n.new('ShaderNodeTexNoise');tx.location=(-912,350-j*422);l(uv,tx.inputs[0])
        tx.inputs['Scale'].default_value=f;tx.inputs['Detail'].default_value=5 if j==0 else 2;tx.inputs['Roughness'].default_value=.66
        fields.append(tx.outputs[0])
    cr=n.new('ShaderNodeValToRGB');cr.location=(-625,410);r=cr.color_ramp
    r.elements[0].position=.282;r.elements[0].color=rgb(tint)
    r.elements[1].position=.588;r.elements[1].color=rgb(col)
    r.elements.new(.69).color=tuple(.58*k for k in rgb(col)[:3])+(1,)
    if metal>.4:r.elements.new(.738).color=rgb('a65125')
    l(fields[0],cr.inputs[0])
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.35;mix.location=(-223,508)
    l(cr.outputs[0],mix.inputs[1]);l(fields[1],mix.inputs[2]);l(mix.outputs[0],bs.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.location=(-198,-30);bump.inputs['Strength'].default_value=rug;bump.inputs['Distance'].default_value=.007
    l(fields[1],bump.inputs['Height']);l(bump.outputs[0],bs.inputs['Normal'])
    return m
for args in [
    ('Графит','3f4141','161b1d',5,.59,.74),('Руда','85442c','241f1e',3,.71,.57),
    ('Никель','999794','514334',4,.37,.8),('Дюраль','626976','242426',5,.61,.56),
    ('Пепел','786359','302d29',2.45,.84,0),('Шоссе','424547','262524',2.5,.84,.05,.78),
    ('Оцинковка','8d8c82','423934',4.5,.44,.67),('Стоп','b7331e','541a13',5,.66,.45),
    ('Полоса','f3d8a8','928068',6,.72,.18),('Панцирь','5d634c','2b3326',3,.53,.46),
    ('Эмаль','b9813f','744122',5,.57,.51),('Стволы','382b24','181719',2,.88,.05,.4,(6,7,.9)),
    ('Фанера','ae8051','503b2a',2,.9,.01,.52,(.58,9,6.7)),('Доска','8c6b49','352c25',3,.86,.03,.57,(.74,8,7)),
    ('Брезент','9b8f68','544738',3,.95,0),('Обод','292629','13151a',1.7,.84,.05),
    ('Окисел','748285','394338',2,.57,.57),('Песок','aa8056','694829',2,.92,.015)]:
    patina(*args)
for key,col in [('Пустота','0e0d0e'),('Трава','665138'),('Тростник','ac8253'),('Зола','453532'),('Пыль','d8a05a'),('Сучья','231f1a'),('Антрацит','16191b')]:
    simple(key,col,.81,.03)
def wire(c,name,pts,radius,key,root=None,res=1):
    data=b.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=radius;data.bevel_resolution=res;data.resolution_u=1
    line=data.splines.new('POLY');line.points.add(len(pts)-1)
    for q,point in zip(line.points,pts):q.co=tuple(point)+(1,)
    obj=b.data.objects.new(name,data);c.objects.link(obj);data.materials.append(mats[key]);obj.parent=root
    return obj
def bulb(c,name,pos,color,power,radius,parent=None):
    d=b.data.lights.new(name,'POINT');d.energy=power;d.color=color;d.shadow_soft_size=radius
    o=b.data.objects.new(name,d);c.objects.link(o);o.location=pos;o.parent=parent
    return o
def sun(c,dir,energy,tint,angle=.128):
    ld=b.data.lights.new('Солнце','SUN');ld.energy=energy;ld.angle=angle;ld.color=tint
    o=b.data.objects.new('Низкий свет',ld);c.objects.link(o);o.location=dir;aim(o,(0,0,0));return o
def cam3(c,name,loc,target,lens=45,fstop=0):
    d=b.data.cameras.new(name);d.lens=lens;d.clip_start=.022;d.clip_end=650;d.passepartout_alpha=1
    o=b.data.objects.new(name,d);c.objects.link(o);o.location=loc;aim(o,target)
    if fstop:
        d.dof.use_dof=True;d.dof.focus_distance=(V(loc)-V(target)).length;d.dof.aperture_fstop=fstop;d.dof.aperture_blades=7
    return o
def renderstill(o,where,width=1200,height=720,samples=12):
    sc.camera=o;sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.cycles.samples=samples;sc.render.filepath=str(where);b.ops.render.render(write_still=True)
    print('FRAME',where,flush=True)
class Factory:
    # Geometry is grouped by material and cell layer. Small details are single meshes, avoiding operator overhead.
    def __init__(self,c,title,origin=(0,0,0),spin=0,parent=None):
        self.title=title;self.c=c;self.stream=defaultdict(lambda:([],[]));self.origin=V(origin);self.rotation=rot(spin);self.parent=parent
    def add(self,key,pts,faces):
        vs,fs=self.stream[key];shift=len(vs);vs.extend(pts);fs.extend([tuple(di+shift for di in f) for f in faces])
    def cube(self,key,point,w,h,d,a=None):
        x,y,z=w*.5,h*.5,d*.5
        verts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        p=V(point)
        if a is not None:
            m=a if isinstance(a,Matrix) else rot(a)
            vs=[p+m@V(v) for v in verts]
        else:vs=[p+V(v) for v in verts]
        self.add(key,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def rod(self,key,a,d,r,t=None,n=10):
        start,end=V(a),V(d);direction=(end-start).normalized()
        if t is None:t=r
        k=direction.orthogonal().normalized();j=direction.cross(k).normalized()
        ring=[k*cos(q*tau/n)+j*sin(q*tau/n) for q in range(n)]
        vs=[start+q*r for q in ring]+[end+q*t for q in ring]
        self.add(key,vs,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    def stone(self,key,pos,scale,power=.8,perturb=.12,n=8,steps=6,spin=0):
        def exp(a):return math.copysign(abs(a)**power,a)
        center=V(pos);m=rot(spin);vs=[center-V((0,0,scale[2]))];fs=[]
        for i in range(1,steps):
            p=pi*i/steps
            for j in range(n):
                q=tau*j/n
                v=V((exp(sin(p))*exp(cos(q))*scale[0],exp(sin(p))*exp(sin(q))*scale[1],-exp(cos(p))*scale[2]))
                vs.append(center+m@v*R(1-perturb,1+perturb))
        top=len(vs);vs.append(center+V((0,0,scale[2])))
        for j in range(n):
            fs.append((0,1+(j+1)%n,1+j));fs.append((top,top-n+j,top-n+(j+1)%n))
        for i in range(steps-2):
            for j in range(n):
                a=1+n*i+j;d=1+n*i+(j+1)%n;fs.append((a,d,d+n,a+n))
        self.add(key,vs,fs)
    def finish(self,bevel=0):
        objs=[]
        for key,(vs,fs) in self.stream.items():
            if not vs:continue
            name=self.title+'  /  '+key
            m=b.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
            m.materials.append(mats[key])
            o=b.data.objects.new(name,m);self.c.objects.link(o)
            o.parent=self.parent;o.location=self.origin;o.rotation_euler=self.rotation.to_euler()
            if bevel and key not in ['Брезент','Трава','Тростник','Пепел']:
                mod=o.modifiers.new('Завал кромки','BEVEL');mod.width=bevel;mod.segments=2;mod.harden_normals=True;mod.use_clamp_overlap=False
                mod.limit_method='ANGLE';mod.angle_limit=.55
            objs.append(o)
        return objs
