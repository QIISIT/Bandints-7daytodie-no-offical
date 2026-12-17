"""Executed with cast.py's prepared studio and instanced trio."""
sc.collection.children.link(source)
g=collection('Фоны, свет и камеры')
castcams={};closecams={}
for i,role in enumerate(order):
    coll,root,bones=cast[role]
    x=7+4.6*i
    pos=(x,0,0);coll.instance_offset=pos;root.location=pos
    stage=collection('Пост   /   '+title[role],g)
    lights(stage,x,0)
    backdrop(stage,x,0,4.5)
    castcams[role]=camera(stage,'Рост    /    '+title[role],(x+.307,-4.963,1.248),(x,0,.925),3.04)
    off=.29 if role in ('Runner','Cashier','Breacher','Marksman') else -.283
    closecams[role]=camera(stage,'Деталь    /    '+title[role],(x+off,-2.956,1.65),(x,-.012,1.405),1.238)
row=collection('Общий сбор')
for i,role in enumerate(['Bruiser','Runner','Lookout','Cashier','Marksman','Breacher','RoadCaptain','Sentry']):
    x=-10+(i-3.5)*.955
    place_instance(row,cast[role][0],role,(x,.067*abs(i-3.5),0),(.21 if i<3 else -.18 if i>4 else .02))
for i in range(4):lights(row,-10+(i-1.5)*2,0)
backdrop(row,-10,0,10.22)
gang=camera(row,'Весь состав',(-10,-6.5,1.297),(-10,0,.953),7.935)
exposure('RedMile-Band',wide,2540,1660,48)
exposure('RedMile-Crew',portrait,2820,1380,48)
exposure('RedMile-Rollcall',gang,4272,1080,40)
exposure('Roster-check',gang,1680,452,8)
exposure('Team-web',portrait,1250,628,20)
sc.camera=wide;sc.frame_start=1;sc.frame_end=187
for n,(label,cam) in enumerate([('Отряд',wide)]+[(title[r],castcams[r]) for r in order]+[('Вся банда',gang)]+[('Деталь '+title[r],closecams[r]) for r in order]+[('Трое',portrait)]):
    mark=sc.timeline_markers.new(label,frame=1+n*10);mark.camera=cam
sc.frame_set(1)
sc.render.resolution_x=2400;sc.render.resolution_y=1580;sc.cycles.samples=40;sc.render.filepath='//RedMile-Band-Render.png'
sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.device='CPU';sc.render.use_persistent_data=False
sc.view_settings.exposure=.0
for obj in sc.objects:obj.select_set(False)
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=13
            space.overlay.show_overlays=False
            space.shading.color_type='TEXTURE'
            space.shading.light='STUDIO'
            space.shading.show_cavity=True
            space.shading.show_specular_highlight=True
            space.shading.type='MATERIAL'
            space.shading.use_scene_world=False
            space.shading.use_scene_lights=False
            space.shading.studiolight_rotate_z=.584
            space.shading.studiolight_background_alpha=0
            space.shading.studiolight_intensity=.817
            space.clip_start=.005
            space.clip_end=230
        elif area.type=='OUTLINER':area.spaces.active.show_restrict_column_render=True
txt=b.data.texts.new('01_Состав банды.txt')
txt.write("""КРАСНАЯ МИЛЯ   /   БАНДА

Выбери кадр на шкале времени. Стрелки ↑ и ↓ над ней переключают камеры.

01   Бегунья, Кассир, Стрелок в полный рост
11   Кассир
21   Бегунья
31   Дозорная
41   Штурмовик
51   Вышибала
61   Стрелок
71   Часовая
81   Старший дозора
91   Восемь бойцов в ряд
101–171   Крупные планы в том же порядке
181   Поясной портрет троих

Num 0 — свободный обзор, Num . — приблизить выделенный объект, F12 — рендер.
В «ПЕРСОНАЖИ» у каждого бойца есть исходные детали, сгруппированные по суставам.
Для редактирования выбери кадр с одним бойцом. Общие кадры показывают экземпляры этих коллекций.
Раскрой «Суставы» для управления деталями. Здесь используются обычные родительские связи объектов.
Тела, шлемы, броня, подсумки и маски собраны тем же кодом и с теми же UV, что и в моде.
Оружие и перчатки моделировались для студии. В самой игре их заменяют предметы персонажа.
Игра использует более лёгкие карты. Эта сцена хранит полноразмерные карты внутри файла.
Для редактирования нашивок и наплечников с экспортом открой RedMile-Gear.blend.
Для работы с полным костюмом и его экспортом открой второй текст.
""")
if (base/'ExportBodies.py').exists():
    ex=b.data.texts.new('02_Экспорт_костюмов.py');ex.write((base/'ExportBodies.py').read_text());ex.use_module=False
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='TEXT_EDITOR':area.spaces.active.text=txt
b.ops.file.pack_all()
for i in b.data.images:
    if i.packed_file:i.filepath='//Materials/'+i.name
print('CHECK',len([i for i in b.data.images if i.packed_file]),'maps',len(sc.timeline_markers),'cameras',len(sc.objects),'objects',flush=True)
b.ops.wm.save_as_mainfile(filepath=str(art/'RedMile-Band.blend'),compress=True)
