from pathlib import Path
D=Path(__file__).resolve().parent
for src in ['start','buildings','foliage']:
    exec(compile((D/(src+'.py')).read_text(),str(D/(src+'.py')),'exec'))
lighting_group=collection('00   Свет')
sky=sun(lighting_group,(-9,-13,17),2.78,(1,.765,.525),.24)
bg.inputs['Color'].default_value=(.537,.663,.96,1);bg.inputs['Strength'].default_value=.58
sc.view_settings.exposure=.26
sc.name='Красная миля   /   Заставы'
sc.frame_start=1;sc.frame_end=72
members=collection('Исходники моделей')
roster(members,order)
sc.collection.children.unlink(members)
for i,title0 in enumerate(['Шлагбаум','Ретранслятор','Касса №7']):
    if 'SITE' in os.environ and str(i)!=os.environ['SITE']:continue
    c=collection('0%d    •    '%(i+1)+title0)
    r=7+i
    grid,flags,fires,lamps,slots=fort_scene(c,i,show_lights=True)
    pcs=collection('06   Караул',c)
    for unit,coordinates,tier in slots:
        warrior=place_instance(pcs,cast[unit][0],unit,tuple(V(coordinates)+Z*.015),R(-.71,.71))
        warrior['С уровня подготовки']=tier
    print('FORT',i,len(grid),len(flags),fires,slots,flush=True)
    g=Factory(c,'Остров')
    for h,offset,key in [(-2.25,3,'Пепел'),(-2.44,2.96,'Графит'),(-2.58,2.49,'Стоп'),(-2.67,2.41,'Графит')]:
        g.cube(key,(0,0,h),2*r+offset*2,2*r+offset*2,.17)
    for q in range(185):
        x,y=R(-r-2.5,r+2.5),R(-r-2.5,r+2.5)
        if abs(x)<r+.7 and abs(y)<r+.7 or abs(x)<1.55:continue
        k=R(.08,.31)
        g.stone('Пепел',(x,y,-2.18),(k,k*.836,k*R(.34,.59)),.98,.18,n=7,steps=4,spin=R(0,3))
    for dx in (-1.108,1.108):g.cube('Полоса',(dx,-r-2.51,-2.152),.082,.956,.02)
    g.finish(.015)
    weedy(c,r)
    footer=Factory(c,'Подиум')
    footer.cube('Антрацит',(0,0,-2.973),2*(r+2.46),2*(r+2.46),.49)
    footer.cube('03 / Проём',(0,0,-3.257),90,145,.08)
    footer.finish(.016)
    for obj in c.all_objects:
        if obj.name.startswith('Подиум  /  03 / Проём'):obj.visible_shadow=False

    lights2=collection('05   Освещение',c)
    lighting(lights2,'Левый край',(-9,10,13),(0,0,1),2886,11,(1,.38,.17),.33)
    lighting(lights2,'Контровой',(12,7,9),(2,0,3),4233,11,(.58,.739,1),.43)
    lighting(lights2,'Камера',(2,-17,12),(0,0,1),1468,10,(.996,.91,.73),.5)
    offset=V((i*94,0,0))
    for o in list(c.all_objects):
        if not o.parent:o.location+=offset
    near=(0,0,.86 if i==0 else 2.52 if i==1 else 1.17)
    spot=V((-16 if i!=1 else 15,-31,20))+offset
    target=V(near)+offset
    cam=camera(c,'0%d   /   '%(i+1)+title0,spot,target,(32.06,36.78,39.44)[i])
    sc.timeline_markers.new(title0,frame=1+i*24).camera=cam
    sc.frame_set(i*24+1);sc.camera=cam
    high=os.getenv('HQ')=='1'
    renderstill(cam,art/('Fort%d.png'%i),*( (2360,1714,28) if high else (1032,750,7)))
    if not high:continue
    renderstill(cam,art/('Field%d.png'%i),926,688,12)
    if i==0:cam0=cam
if os.getenv('HQ')=='1' and 'SITE' not in os.environ:
    sc.camera=cam0;sc.frame_set(1)
    sc.render.resolution_x=2360;sc.render.resolution_y=1714;sc.cycles.samples=28
    sc.render.filepath='//Застава_';sc.render.use_persistent_data=False
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.region_3d.view_perspective='CAMERA'
                v.region_3d.view_camera_zoom=9;v.clip_end=750
    b.ops.file.pack_all()
    b.ops.wm.save_as_mainfile(filepath=str(art/'RedMile-Outposts.blend'),compress=True)
