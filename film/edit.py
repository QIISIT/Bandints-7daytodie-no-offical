"""Cut list. Markers, camera animation, the rack focus and impulse response
are all ordinary Blender data in the saved scene."""
def aimRig(label,first,last,fstop,track,impacts=(),hand=.004):
    global primary
    start,end,mm,roll=track(first,0)
    lens=cam3(cameras,label,start,end,mm,fstop)
    marker=sc.timeline_markers.new(label,frame=first);marker.camera=lens
    for f in range(first-1,last+2):
        t=sat((f-first)/(last-first))
        p,q,mm,roll=track(f,t)
        i=sum([math.exp(-.308*(f-k))*sin(1.391+.921*(f-k)) for k in impacts if 0<=f-k<=16])
        p=V(p)+V((sin(.201*f)+.31*sin(.078*f),sin(.163*f),cos(.134*f)+.47*cos(.319*f)))*hand
        q=V(q)+V((.621*cos(.068*f)+.243*sin(.315*f),sin(.12*f),.67*sin(.094*f)+.15*sin(.53*f)))*hand
        q+=V((-.011*i,-.034*i,.048*i))
        p+=V((.011*i,-.024*i,-.001*i))
        pose(lens,p,(q-p).to_track_quat('-Z','Y').to_matrix()@rot(roll+.73*hand*sin(f*.056)-.016*i),f)
        lens.data.lens=mm;kv(lens.data,'lens',f)
        lens.data.dof.focus_distance=(p-q).length;kv(lens.data.dof,'focus_distance',f)
    if first==1:primary=lens
    return lens
def track(a,d,b,e,lo,hi,orig=(0,0,0),r0=0,r1=0,weight=.29):
    def evalTrack(k,t):
        u=mix(t,ease(0,1,t),weight)
        return V(orig)+V(a).lerp(V(d),u),V(orig)+V(b).lerp(V(e),u),mix(lo,hi,u),mix(r0,r1,u)
    return evalTrack
def runwith(f,t):
    y=-12.844-(f-255)*1.581/15.48
    x=-.488-.36*t+.19*sin(t*5)
    u=ease(.13,1,t)
    h=sin((f-250)*tau/7.74)
    return (x+1.37-1.301*t,y-4.67+2.19*t,-1.368+.876*u+.039*h),(x,y-.211,-1.154+.364*u+.013*h),36+6*t,.043*sin(t*4.651)-.019
def squad(f,t):
    w=ease(.53,.992,t)
    return (.256+1.421*t,-14.615-.144*sin(pi*t),-.97+.273*t),(1.94+.517*w,-12.34+.485*w,-.869+.185*w),45+6*t,-.035+.066*t
def chest(f,t):
    u=mix(t,ease(.133,.764,t),.74)
    return strong+V((1.337-1.196*u,-2.664+.863*u,1.068+1.32*u)),strong+V((.024-.114*t,-.218+.231*u,.427+.047*u)),54-2*u,-.025+.063*t
aimRig('I   /   Касса №7',1,96,6,track((-3.61,-31.3,-1.17),(-.41,-21.94,.727),(.39,-6.44,2.25),(.03,-7.24,2.186),28,28.8,r0=-.047,r1=.003,weight=.145),hand=.018)
aimRig('II   /   88.7',97,168,4.1,track((-.831,-2.31,2.861),(.084,-.908,1.781),(.064,.113,.293),(.016,.413,.465),55,62,radio,-.033,.031,.57),hand=.0019)
aimRig('III   /   Силуэт',169,256,3.6,track((3.317,-7.971,5.438),(3.952,-7.714,5.584),(5.085,-6.424,5.417),(4.917,-6.627,5.533),47.4,52.6,r0=-.028,r1=.033,weight=.397),shots['Sentry'],.0032)
aimRig('IV   /   Бросок',257,336,3.4,runwith,hand=.023)
aimRig('V   /   Вторая линия',337,408,3.7,squad,shots['Lookout']+shots['Breacher'],.009)
aimRig('VI   /   Доля',409,486,4.2,chest,hand=.004)
aimRig('VII   /   Кассир',487,605,3.5,track((-.734,-13.364,.918),(.34,-10.074,1.545),(.018,-8.029,1.171),(-.068,-8.341,1.47),49,49.5,r0=.016,r1=-.025,weight=.586),shots['Cashier'],.005)
aimRig('VIII   /   Красная миля',606,720,5.8,track((-.37,-8.066,-.052),(.182,-9.74,.064),(-.055,-.14,-.02),(.04,-.14,-.027),41,44,titles,.012,-.009,.669),hand=.00086)
sc.camera=primary;sc.frame_set(1)
sc.render.use_motion_blur=True
sc.render.motion_blur_shutter=.341
sc.render.resolution_y=int(os.getenv('HEIGHT','1080'));sc.render.resolution_x=sc.render.resolution_y*16//9
sc.render.image_settings.color_depth='8'
sc.render.use_stamp=False
sc.render.use_overwrite=False
sc.render.use_placeholder=False
sc.cycles.samples=int(os.getenv('SAMPLES','20'))
sc.render.filepath='//Frames/'
if os.getenv('SAVE_FILM'):
    sc.frame_set(522)
    for area in b.context.screen.areas:
        if area.type=='VIEW_3D':
            spc=area.spaces.active
            spc.region_3d.view_perspective='CAMERA'
            spc.region_3d.view_camera_zoom=8
            spc.overlay.show_overlays=False;spc.shading.color_type='MATERIAL'
    b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(art/'RedMile-Intro.blend'),compress=True)
    sc.frame_set(1)
if os.getenv('MOVIE'):
    sc.render.filepath=str(film/'frames')+'/'
    sc.frame_start=int(os.getenv('BEGIN','1'));sc.frame_end=int(os.getenv('END','720'))
    sc.frame_set(sc.frame_start)
    b.ops.render.render(animation=True)
else:
    for f in map(int,os.getenv('DAILIES','4 81 104 142 165 182 227 246 258 281 309 331 341 369 403 417 442 479 499 533 557 583 605 607 690').split()):
        sc.frame_set(f)
        print('SHOT',f,sc.camera.name,flush=True)
        daily('Cut%03d'%f,sc.camera,880,495,9)
