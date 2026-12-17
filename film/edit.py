"""All positions are local to their stage. Focus targets can differ from the
point of aim, for example when the eye goes from a red lamp to the glass.
"""
def camera_path(stage,first,last,label,a,b1,q,r,mm,fstop,roll=(0,0),focus=None,breath=.002,weight=.43,hit=(),arc=(0,0,0),near=.022):
    lens=cam3(cameras,label,stage+V(a),stage+V(q),mm,fstop)
    lens.data.clip_start=near
    lens.data.dof.aperture_blades=9
    lens.data.dof.aperture_ratio=1.12
    m=sc.timeline_markers.new(label,frame=first);m.camera=lens
    for f in range(first-2,last+3):
        t=sat((f-first)/(last-first))
        s=mix(t,ease(0,1,t),weight)
        impulse=sum(math.exp(-.292*(f-k))*cos(1.2*(f-k)) for k in hit if 0<=f-k<18)
        p=V(a).lerp(V(b1),s)+V(arc)*sin(pi*t)
        p+=breath*V((sin(.152*f)+.34*sin(.051*f),cos(.133*f),.51*cos(.122*f)+.17*sin(.34*f)-impulse))
        aimpt=V(q).lerp(V(r),s)
        aimpt+=breath*V((.67*cos(.078*f)+.114*sin(.25*f),.227*cos(.199*f),sin(.091*f)+.24*cos(.281*f)+1.48*impulse))
        fk=V(focus(t)) if focus else aimpt
        axis=(aimpt-p).normalized()
        roll_angle=mix(roll[0],roll[1],s)+.19*breath*cos(.15*f)-.007*impulse
        pose(lens,stage+p,axis.to_track_quat('-Z','Y').to_matrix()@rot(roll_angle),f)
        lens.data.dof.focus_distance=max(.012,axis.dot(fk-p))
        kv(lens.data.dof,'focus_distance',f)
    return lens

if 'A' in island:
    camera_path(gates,1,60,'01   /   Гроза',(-6.406,-18.28,5.32),(1.315,-15.964,2.354),(-.739,-9.38,3.437),(.107,-9.7,2.762),32,3.5,(-.049,.013),breath=.009,weight=.151,arc=(.21,-.23,.12))
if 'B' in island:
    camera_path(booth,61,120,'02   /   За стеной',(.674,-2.163,1.591),(-.324,-1.433,1.536),(-.038,-.141,1.401),(-.033,-.156,1.418),45,3.87,(-.017,.018),breath=.0039,weight=.527,hit=(86,))
    camera_path(booth,121,165,'03   /   Передача',(-.336,-.906,1.304),(-.164,-.681,1.458),(-.183,-.543,1.114),(-.158,-.544,1.108),46,6.9,(-.055,.009),breath=.00085,weight=.48,hit=(143,))
    camera_path(booth,166,255,'04   /   Это Рада',(-.618,-.818,1.489),(-.124,-.756,1.598),(-.004,-.229,1.54),(-.021,-.304,1.592),62,4.8,(.017,-.031),breath=.00183,weight=.265,arc=(-.071,-.042,.023),focus=lambda t:V((-.027,-.287,1.615)).lerp(V((-.021,-.323,1.605)),t))
    camera_path(booth,376,405,'07   /   Щелчок',(-.056,-.689,1.626),(.143,-.561,1.623),(-.01,-.269,1.602),(.043,-.218,1.615),61,6.8,(-.018,.017),breath=.00132,hit=(377,),focus=lambda t:V((-.023,-.294,1.614)).lerp(V((.01,-.237,1.636)),ease(.04,.42,t)))
if 'C' in island:
    camera_path(control,256,300,'05   /   Запись',(.481,-.159,1.342),(.213,-.24,1.207),(.098,-.529,1.25),(.104,-.521,1.156),36,5.1,(.048,-.016),breath=.00065,weight=.316,focus=lambda t:(.091,-.517,1.183),near=.124)
    camera_path(control,301,375,'06   /   Кассир',(-.846,-1.543,1.443),(-.113,-.986,1.672),(-.067,-.224,1.521),(.011,-.241,1.59),53,3.91,(.012,-.031),breath=.00248,weight=.484,focus=lambda t:V((-.186,-.688,1.491)).lerp(V((-.021,-.272,1.618)),ease(.033,.28,t)))
    camera_path(control,406,450,'08   /   Повтор',(.171,-.245,1.236),(.016,-.245,1.19),(-.017,-.531,1.128),(-.04,-.524,1.129),32,6.6,(-.058,-.006),breath=.00091,weight=.48,hit=(427,),near=.103)
    camera_path(control,451,480,'09   /   Перемотка',(-.247,-.307,1.427),(-.034,-.308,1.358),(-.076,-.525,1.333),(-.052,-.501,1.324),34,4.1,(.031,-.069),breath=.00122,weight=.25,hit=(456,),near=.053)
if 'D' in island:
    camera_path(hatch,481,540,'10   /   Под дверью',(-.153,-.477,.14),(-.017,-.359,.324),(.002,.009,.045),(-.003,-.149,.002),45,5.28,(.02,-.035),breath=.00076,weight=.372,focus=lambda t:(0,.046-.201*ease(.022,.74,t),.01))
    camera_path(shelter,541,648,'11   /   Письмо',(-.024,-.148,.488),(.003,-.081,.41),(-.026,.001,.004),(.0,-.002,.004),53,10.2,(-.066,-.013),breath=.00047,weight=.55)
    camera_path(logo,649,720,'12   /   Красная миля',(-.766,-5.76,.279),(.188,-6.38,.011),(-.061,-.076,.046),(.008,-.076,-.002),41,7.16,(.021,-.003),breath=.0011,weight=.49)
sc.frame_set(1)
sc.camera=min(sc.timeline_markers,key=lambda m:m.frame).camera
sc.render.resolution_y=int(os.getenv('HEIGHT','1080'))
sc.render.resolution_x=sc.render.resolution_y*16//9
sc.render.image_settings.color_depth='8'
sc.render.use_stamp=False
sc.render.use_overwrite=False
sc.render.use_placeholder=False
sc.cycles.samples=int(os.getenv('SAMPLES','40'))
sc.render.filepath='//RedMile-Frames/'
if os.getenv('SAVE_FILM'):
    load_module('pack_local')
if os.getenv('MOVIE'):
    sc.render.filepath=str(Path(os.getenv('FRAME_DIR',str(film/'frames'))).resolve())+'/'
    sc.frame_start=int(os.getenv('BEGIN','1'))
    sc.frame_end=int(os.getenv('END','720'))
    if not 1 <= sc.frame_start <= sc.frame_end <= 720:
        raise ValueError('Expected 1 <= BEGIN <= END <= 720.')
    sc.frame_set(sc.frame_start)
    b.ops.render.render(animation=True)
else:
    out=film/'dailies';out.mkdir(exist_ok=True)
    for f in map(int,os.getenv('DAILIES','9 52 83 139 193 266 332 388 431 465 507 612 681').split()):
        sc.frame_set(f)
        print('SHOT',f,sc.camera.name,flush=True)
        sc.render.filepath=str(out/('Cut%03d.png'%f))
        b.ops.render.render(write_still=True)
