"""Tools shared by the new sets, camera rigs and mechanical animation.
All movement is baked into Blender channels. No handlers or external drivers.
"""
import subprocess as sp

def sat(x):
    return max(0., min(1., x))

def ease(a,b,t):
    u=sat((t-a)/(b-a))
    return u*u*(3-2*u)

def mix(a,b,t):
    return a+(b-a)*t

def kv(o,path,f):
    o.keyframe_insert(data_path=path,frame=f)

def move(o,p,f):
    o.location=p
    kv(o,'location',f)

def pose(o,p,r,f,scale=None):
    move(o,p,f)
    if o.rotation_mode!='QUATERNION':
        q=o.rotation_euler.to_quaternion()
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=q
    q=r.to_quaternion() if isinstance(r,Matrix) else Euler(r).to_quaternion()
    q.make_compatible(o.rotation_quaternion)
    o.rotation_quaternion=q
    kv(o,'rotation_quaternion',f)
    if scale is not None:
        o.scale=scale
        kv(o,'scale',f)

def fold(a,b,u,v,bend):
    d=b-a
    distance=max(d.length,.0001)
    d.normalize()
    length=max(0,min(u,(u*u+distance**2-v*v)/(2*distance)))
    return a+d*length+across(d,bend)*max(.00004,u*u-length*length)**.5

def active(watts,lamp):
    for f,p in watts:
        lamp.data.energy=p
        kv(lamp.data,'energy',f)
    return lamp

def emit(key,values):
    s=mats[key].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f,w in values:
        s.default_value=w
        kv(s,'default_value',f)

def tilt(x):return Matrix.Rotation(x,3,'X')
def turn(y):return Matrix.Rotation(y,3,'Y')
def bell(x):return math.exp(-x*x)

class Bench(Factory):
    def disk(self,key,x,y,z,r,depth,points=40):
        self.rod(key,(x,y,z),(x,y,z+depth),r,n=points)
    def rim(self,key,x,y,z,r,dr,dz,segments=64,arcs=(0,tau)):
        # A ring or partial arc. The ends are capped to take a bevel.
        a0,a1=arcs
        full=a1-a0>=tau-.0001
        m=segments if full else segments+1
        vs=[];fs=[]
        for i in range(m):
            a=mix(a0,a1,i/segments)
            for rad,h in [(r-dr,z),(r,z),(r,z+dz),(r-dr,z+dz)]:
                vs.append((x+rad*cos(a),y+rad*sin(a),h))
        for i in range(segments):
            p=4*i;q=4*((i+1)%m)
            for j in range(4):
                k=(j+1)%4
                fs.append((p+j,q+j,q+k,p+k))
        if not full:
            fs.extend([(0,1,2,3),tuple(reversed(range(4*m-4,4*m)))])
        self.add(key,vs,fs)
    def screw(self,x,y,z,r=.0034):
        self.disk('Матовая сталь',x,y,z,r*1.26,r*.12,18)
        self.disk('Хром',x,y,z+r*.10,r,r*.382,14)
        self.cube('Уголь',(x,y,z+r*.49),1.61*r,r*.292,r*.086,R(0,pi))
    def slot(self,key,x,y,z,w,h,d,rounded=True):
        # Long slots with matching semicircular ends.
        rr=min(w,h)*.5
        self.cube(key,(x,y,z+d*.5),w-(2*rr if w>h else 0),h-(2*rr if h>w else 0),d)
        if rounded:
            for side in (-1,1):
                self.disk(key,x+max(0,w-h)*.5*side,y+max(0,h-w)*.5*side,z,rr,d,16)

def tube(c,parent,name,p,key,r=.003,closed=False,smooth=True):
    """Cable or bead, with round cross section."""
    d=b.data.curves.new(name,'CURVE')
    d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2
    d.resolution_u=7 if smooth else 1
    if smooth:
        s=d.splines.new('BEZIER');s.bezier_points.add(len(p)-1)
        for v,q in zip(s.bezier_points,p):
            v.co=q
            v.handle_left_type=v.handle_right_type='AUTO'
    else:
        s=d.splines.new('POLY');s.points.add(len(p)-1)
        for v,q in zip(s.points,p):v.co=tuple(q)+(1,)
    s.use_cyclic_u=closed
    o=b.data.objects.new(name,d);c.objects.link(o)
    o.parent=parent;d.materials.append(mats[key])
    return o

def light(c,root,name,loc,dest,watts,w,h,col):
    d=b.data.lights.new(name,'AREA')
    d.energy=watts;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=col
    o=b.data.objects.new(name,d);c.objects.link(o)
    o.parent=root;o.location=loc;aim(o,dest)
    return o

def spot(c,root,name,loc,dest,watts,angle,col,size=.032):
    d=b.data.lights.new(name,'SPOT')
    d.energy=watts;d.spot_size=angle;d.spot_blend=.52;d.color=col;d.shadow_soft_size=size
    o=b.data.objects.new(name,d);c.objects.link(o)
    o.parent=root;o.location=loc;aim(o,dest)
    return o

def script(c,parent,name,location,orient=(0,0,0)):
    return pivot(name,c,parent,location,orient)

fonts={}
def getfont(style):
    if style not in fonts:
        env,file,fallback={
            'title':('FONT_TITLE','OpenSans-CondensedExtraBold.ttf','sans:bold'),
            'mono':('FONT_MONO','DejaVuSansMono-Bold.ttf','mono:bold'),
        }[style]
        fn=Path(os.getenv(env,'/usr/share/fonts/TTF/'+file))
        if not fn.is_file():
            fn=sp.check_output(['fc-match','-f','%{file}',fallback],text=True)
        fonts[style]=b.data.fonts.load(str(fn),check_existing=True)
    return fonts[style]

# Cache local font bounds before parenting. Avoid a dependency-graph update per
# label once the two character rigs and their baked keys are in the scene.
fontboxes={}
def label(c,parent,text,p,width,key='Трафарет',height=None,style='mono',angle=(0,0,0),spc=1.,depth=.001):
    font=getfont(style)
    txt=b.data.curves.new(text,'FONT')
    txt.body=text;txt.font=font;txt.space_character=spc
    txt.align_x='CENTER';txt.align_y='CENTER'
    txt.extrude=depth;txt.bevel_depth=depth*.15;txt.bevel_resolution=2;txt.resolution_u=7
    o=b.data.objects.new(text,txt);c.objects.link(o)
    txt.materials.append(mats[key])
    box=(text,style,spc)
    if box not in fontboxes:
        b.context.view_layer.update()
        points=list(o.bound_box)
        xmin,ymin=[min(v[i] for v in points) for i in (0,1)]
        xmax,ymax=[max(v[i] for v in points) for i in (0,1)]
        fontboxes[box]=((xmin+xmax)*.5,(ymin+ymax)*.5,xmax-xmin,ymax-ymin)
    x,y,w,h=fontboxes[box]
    a=width/max(.00005,w)
    d=height/max(.00005,h) if height else a
    o.scale=(a,d,a);o.rotation_euler=angle;o.parent=parent
    o.location=V(p)-o.rotation_euler.to_matrix()@V((x*a,y*d,0))
    return o

def optics():
    # Very light halation only in saturated highlights, before AgX.
    tree=b.data.node_groups.new('Линза   /   Ореолы','CompositorNodeTree')
    sc.compositing_node_group=tree
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    a=tree.nodes.new('CompositorNodeRLayers');a.location=(-350,0)
    g=tree.nodes.new('CompositorNodeGlare');g.location=(0,0)
    g.inputs['Type'].default_value='Fog Glow'
    g.inputs['Quality'].default_value='Medium'
    g.inputs['Threshold'].default_value=1.12
    g.inputs['Smoothness'].default_value=.36
    g.inputs['Strength'].default_value=.28
    g.inputs['Size'].default_value=.62
    dst=tree.nodes.new('NodeGroupOutput');dst.location=(380,0)
    tree.links.new(a.outputs['Image'],g.inputs[0])
    tree.links.new(g.outputs['Image'],dst.inputs[0])
    sc.render.use_compositing=True
    sc.render.compositor_device='GPU' if sc.cycles.device=='GPU' else 'CPU'

def filmstock():
    for name,bright,dark,f,r,m,bump,anis in [
        ('Зелёная эмаль','406965','122729',24,.41,.45,.19,None),
        ('Шпон','684733','241c1b',6,.47,.06,.25,(1,13,11)),
        ('Матовая сталь','464c50','14191d',15,.39,.77,.17,None),
        ('Кровавая эмаль','b72f1f','451211',23,.38,.51,.15,None),
        ('Молочная эмаль','dcd1a6','74604a',17,.57,.17,.13,None),
        ('Горчица','eb9b28','85471c',16,.49,.22,.15,None),
        ('Патина','c58748','542c18',24,.43,.77,.21,None),
        ('Шёлк','384342','132322',25,.86,.05,.36,(6,1,1)),
    ]:
        patina(name,bright,dark,f,r,m,bump,anis)
    for name,color,r,m,g in [
        ('Трафарет','f1e4c4',.50,.14,.13),('Уголь','0b1014',.73,.07,.17),
        ('Хром','aab0b1',.27,.89,.12),('Золото','dc9954',.30,.82,.15),
        ('Бакелит','201e1f',.29,.14,.16),('Шнур','12181a',.46,.12,.14),
        ('Свинец','55544d',.46,.57,.12),('Смола','352721',.32,.22,.15),
        ('Тесьма','d9bd63',.67,.11,.26),('Разметка','b64132',.39,.21,.09),

        ('Спецодежда','21545b',.78,.023,.40),('Окантовка','0c252c',.66,.1,.23),
    ]:
        simple(name,color,r,m,g)
    for key,col,low in [('Кожа','453935','1e1918'),('Вставки','695039','362a26')]:
        item=patina(key,col,low,181,.65,.057,.41)
        for node in item.node_tree.nodes:
            if node.type=='TEX_NOISE' and node.inputs['Scale'].default_value==105:
                node.inputs['Scale'].default_value=1034
            if node.type=='BUMP':node.inputs['Distance'].default_value=.00044
    for key,col,amp in [
        ('Светодиод','ff361b',10.),('Неон','65eddf',4.),
        ('Радиолампа','ffad4d',3.4),('Люминофор','e5f6cb',.75),
        ('Стрелка','ff3211',1.5),('Дежурный','e39f45',2.),
        ('Ртуть','a4e1ff',5.5),('Блик','aacbd6',.36),
    ]:glow(key,col,amp)
