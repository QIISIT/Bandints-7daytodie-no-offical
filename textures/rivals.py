"""Side-by-side editable Red Mile and Breaker costumes. Run after make-textures and make-bodies."""
from pathlib import Path
base=Path(__file__).resolve().parent
exec(compile((base/'cast.py').read_text().split("if __name__=='__main__'")[0],str(base/'cast.py'),'exec'))
# This scene uses the same mesh pieces and texture swaps as the client.
sc.name='Красная миля    /    Чужой пост'
sc.render.threads=6
sc.cycles.device='CPU';sc.view_settings.exposure=-.12
sc.render.use_persistent_data=True
source=collection('Люди у заставы')
roster(source,order)
alternate={}
def variant(original,key,family,label):
    old=material(original)
    new=old.copy();new.name=label;new.diffuse_color=rgb('1f7189')
    for u in new.node_tree.nodes:
        if u.type!='TEX_IMAGE' or not u.image:continue
        last=Path(u.image.name).stem[-1]
        if last!='C' and family==original:continue
        name=(key if last=='C' else family)+'_'+last+'.png'
        u.image=b.data.images.load(str(base/'Materials'/name),check_existing=True)
        u.image.colorspace_settings.name='sRGB' if last=='C' else 'Non-Color'
        u.image.alpha_mode='CHANNEL_PACKED'
    alternate[original]=new
variant('Mile','Patina','Mile','Отбойники  /  Эмаль')
variant('Badge','Breaker','Breaker','Отбойники  /  Знак')
variant('Kerchief','Icewrap','Kerchief','Отбойники  /  Платок')
blue=['RoadCaptain','Breacher','Lookout','Marksman']
for i,role in enumerate(order):
    cl,handle,rig=cast[role]
    handle['RM_Side']='Отбойники' if role in blue else 'Красная миля'
    if role in blue:
        for obj in cl.all_objects:
            surf=obj.get('RM_Material')
            if surf in alternate and obj.type=='MESH':
                obj.data.materials[0]=alternate[surf]
    x=10+4*i
    handle.location=(x,0,0);cl.instance_offset=handle.location
for name,mat,col in [('Жар','da381b',(1,.13,.038,1)),('Лёд','45c1e7',(.09,.68,1,1))]:
    simple(name,mat,.43,.29,.33)
    bs=mats[name].node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=col;bs.inputs['Emission Strength'].default_value=2.2
def stage(stage,x,width):
    backdrop(stage,x,0,width)
    box(stage,'Передний план',(x,-5.08,-.033),(width,4.68,.052),'01 / Верстак')
    for sign,word,shade in [(-1,'Жар',(1,.16,.045)),(1,'Лёд',(.086,.62,1))]:
        lighting(stage,'Контур  /  '+word,(x+sign*width*.255,.91,2.09),(x+sign*.56,0,1.29),143,2.98,shade,.19)
        for j in range(int(width*3.2)):
            px=x+sign*(.018+j*.154)
            box(stage,'Рифление',(px,1.351,1.22),(.078,.041,3.1),'05 / Студия',.015)
        for j in range(3):
            box(stage,'Сигнальная полоса',(x+sign*width*.335,1.276,1.29+.122*j),(width*.168,.018,.023),word,.006)
    box(stage,'Ворота',(x,1.245,1.087),(.168,.071,2.66),'03 / Проём',.014)
    for sign,word in [(-1,'Жар'),(1,'Лёд')]:
        for h in range(6):
            box(stage,'Лампа',(x+sign*.04,1.2,.22+.37*h),(.018,.022,.236),word,.005)
    lighting(stage,'Мягкий свет',(x-.52,-1.91,3.27),(x,0,1.11),171,2.13,(1,.84,.71),.7)
    lighting(stage,'Холодный свет',(x+1.04,-1.49,1.29),(x,0,1.21),34,1.81,(.71,.86,1),.7)
    lighting(stage,'Под ногами',(x,-.9,.25),(x,0,1.29),15,1.45,(.84,.81,.7),.57)
crew=collection('Два дозора')
for r,x,y,a in [('Runner',-1.43,.105,.38),('Cashier',-.565,-.05,.58),('Breacher',.551,-.082,-.42),('RoadCaptain',1.502,.093,.085)]:
    member=place_instance(crew,cast[r][0],r,(x,y,0),a)
    if r in ('Runner','RoadCaptain'):
        for t in (1,2,3,4):
            member.hide_render=t==3;member.keyframe_insert('hide_render',frame=t)
stage(crew,0,5.32)
wide=camera(crew,'Стороны',(0,-5.31,1.15),(0,0,.96),4.09)
near=camera(crew,'Граница',(0,-6.4,1.31),(0,0,1.355),3.696)
duo=camera(crew,'Разговор',(0,-6.4,1.48),(0,0,1.385),2.04)
row=collection('Восемь ролей')
for i,r in enumerate(['Bruiser','Sentry','Runner','Cashier','Breacher','RoadCaptain','Lookout','Marksman']):
    place_instance(row,cast[r][0],r,(-10+(i-3.5)*.985,.059*abs(i-3.5),0),.226 if i<4 else -.236)
stage(row,-10,9.75)
for x in (-12.75,-7.25):lights(row,x,0)
all8=camera(row,'Восемь ролей',(-10,-6.92,1.23),(-10,0,.962),8.334)
sc.frame_start=1;sc.frame_end=4;sc.camera=wide
for i,c in enumerate((wide,near,duo,all8)):
    marker=sc.timeline_markers.new(c.name,frame=i+1);marker.camera=c
sc.frame_set(1);sc.render.resolution_x=2560;sc.render.resolution_y=1440;sc.cycles.samples=26
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.region_3d.view_camera_zoom=10
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
if draft:
    exposure('Alliances-Test',wide,996,560,7)
    sc.frame_set(3)
    exposure('Faces-Test',duo,994,531,7)
else:
    sc.render.filepath='//RedMile-Alliances.png'
    b.ops.file.pack_all()
    for im in b.data.images:
        if im.packed_file:im.filepath='//Materials/'+im.name
    b.ops.wm.save_as_mainfile(filepath=str(art/'RedMile-Alliances.blend'),compress=True)
    exposure('RedMile-Alliances',wide,2560,1440,32)
    sc.frame_set(3)
    exposure('RedMile-Rivals',duo,2240,1216,32)
    sc.frame_set(4)
    exposure('RedMile-Lineup',all8,3456,1152,24)
