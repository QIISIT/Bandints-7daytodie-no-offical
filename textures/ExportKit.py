"""Запуск вручную из Blender. Записывает новую папку рядом с открытой копией сцены."""
import bpy,datetime,struct,os
from pathlib import Path
from collections import defaultdict
def export(out):
    if bpy.context.mode!='OBJECT':raise RuntimeError('Выйди из режима редактирования через Tab')
    roles=('Runner','Bruiser','Lookout','Breacher','Marksman','Cashier','RoadCaptain','Sentry')
    panels=defaultdict(list)
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH' or 'RM_Surface' not in obj:continue
        bone=obj.parent
        if not bone or 'RM_Slot' not in bone:raise RuntimeError('Верни родителя детали '+obj.name)
        panels[bone['RM_Role'],bone['RM_Slot'],obj['RM_Surface']].append(obj)
    out.mkdir(exist_ok=False,parents=True)
    gear=out/'Gear';gear.mkdir()
    with open(gear/'RoadKit.rmg','wb') as f:
        def pack(t,*a):f.write(struct.pack('<'+t,*a))
        def label(s):
            name=s.encode('ascii')
            if not 0<len(name)<32:raise RuntimeError('Имя детали слишком длинное')
            pack('B',len(name));f.write(name)
        f.write(b'RMG3');pack('B',len(roles))
        for role in roles:
            cls='rm'+role
            sections=sorted(k for k in panels if k[0]==cls)
            if not 1<=len(sections)<=30:raise RuntimeError(cls+' / число групп вне лимита')
            label(cls);pack('B',len(sections))
            for key in sections:
                _,slot,mat=key
                verts=[];faces=[]
                for ob in panels[key]:
                    mesh=ob.data
                    mesh.calc_loop_triangles()
                    if not mesh.uv_layers.active:raise RuntimeError('Нет UV у '+ob.name)
                    layer=mesh.uv_layers.active.data
                    # Only the mesh transform relative to its own bone is part of the kit.
                    xform=ob.matrix_local
                    pairs={}
                    for tri in mesh.loop_triangles:
                        corners=[]
                        for loop in reversed(tri.loops):
                            vi=mesh.loops[loop].vertex_index
                            u,v=layer[loop].uv
                            group=vi,u,v
                            if group not in pairs:
                                x,y,z=xform @ mesh.vertices[vi].co
                                coords=(-x,z,-y,u,v)
                                if not all(-1.0001<=value<=1.0001 for value in coords):
                                    raise RuntimeError('Проверь размер детали и UV в квадрате 0–1 у '+ob.name)
                                pairs[group]=len(verts)
                                verts.append(coords)
                            corners.append(pairs[group])
                        if len(set(corners))==3:faces.append(corners)
                if not (2<len(verts)<65535 and 0<len(faces)<50000):
                    raise RuntimeError(cls+' / превышен лимит одной группы '+mat)
                pack('B',int(slot));label(mat);pack('HH',len(verts),len(faces))
                for point in verts:pack('5f',*point)
                for face in faces:pack('HHH',*face)
    count=0
    for im in bpy.data.images:
        if im.source!='FILE' or not im.name.endswith(('_C.png','_N.png','_M.png')):continue
        dest=gear/Path(im.name).name
        if im.is_dirty or im.packed_file is None:im.save(filepath=str(dest),save_copy=True)
        else:dest.write_bytes(bytes(im.packed_file.data))
        count+=1
    if count!=20:raise RuntimeError('Проверь имена PNG. Ожидается 20 карт, получено '+str(count))
    message='Экспорт готов   •   '+str(out)
    print(message)
    def draw(m,c):m.layout.label(text=message)
    if not bpy.app.background:bpy.context.window_manager.popup_menu(draw,title='Красная миля',icon='CHECKMARK')
if __name__=='__main__':
    if not bpy.data.filepath:raise RuntimeError('Сначала сохрани файл Blender')
    export(Path(bpy.path.abspath('//'))/('RedMile-Export-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')))
