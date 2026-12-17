"""Ручной экспорт тел. Запуск из Object Mode. Сформирует новую папку рядом со сценой."""
import bpy,datetime,struct
from pathlib import Path
from collections import defaultdict
bones=('LeftArm','RightArm','Spine3','Head','Neck','Hips','LeftForeArm','RightForeArm','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','LeftFoot','RightFoot')
roles=('Runner','Bruiser','Lookout','Breacher','Marksman','Cashier','RoadCaptain','Sentry')
def export(out):
    if bpy.context.mode!='OBJECT':raise RuntimeError('Сначала выйди из режима редактирования')
    out.mkdir(exist_ok=False,parents=True);gear=out/'Gear';gear.mkdir()
    for cat,file,magic in [('Body','RoadCrew.rmc',b'RMC1'),('Kit','RoadKit.rmg',b'RMG3')]:
        groups=defaultdict(list)
        for obj in bpy.context.scene.objects:
            if obj.get('RM_Category')!=cat:continue
            bone=obj.parent;root=bone
            while root and 'RM_Class' not in root:root=root.parent
            if root is None or 'RM_Joint' not in bone:raise RuntimeError('Верни родителя '+obj.name)
            groups[root['RM_Class'],bones.index(bone['RM_Joint']),obj['RM_Material']].append(obj)
        with (gear/file).open('wb') as f:
            def pack(fmt,*data):f.write(struct.pack('<'+fmt,*data))
            def label(key):
                a=key.encode('ascii')
                if not 0<len(a)<32:raise RuntimeError(key)
                pack('B',len(a));f.write(a)
            f.write(magic);pack('B',len(roles))
            for role in roles:
                cls='rm'+role;parts=sorted(k for k in groups if k[0]==cls)
                if not 1<=len(parts)<=(110 if cat=='Body' else 30):raise RuntimeError('Проверь число групп '+cls)
                label(cls);pack('B',len(parts))
                for key in parts:
                    _,slot,mat=key
                    vs=[];fs=[]
                    for obj in groups[key]:
                        mesh=obj.data;mesh.calc_loop_triangles()
                        if not mesh.uv_layers.active:raise RuntimeError('Нет UV у '+obj.name)
                        uv=mesh.uv_layers.active.data
                        ids={}
                        for tri in mesh.loop_triangles:
                            corners=[]
                            for i in reversed(tri.loops):
                                vi=mesh.loops[i].vertex_index
                                u,v=uv[i].uv
                                if (vi,u,v) not in ids:
                                    x,y,z=obj.matrix_local @ mesh.vertices[vi].co
                                    pts=(-x,z,-y,u,v)
                                    if not all(-1.0001<=t<=1.0001 for t in pts):raise RuntimeError('Проверь размер и UV у '+obj.name)
                                    ids[vi,u,v]=len(vs);vs.append(pts)
                                corners.append(ids[vi,u,v])
                            if len(set(corners))==3:fs.append(corners)
                    if not (2<len(vs)<65535 and 0<len(fs)<50000):raise RuntimeError('Размер детали '+mat)
                    pack('B',slot);label(mat);pack('HH',len(vs),len(fs))
                    for point in vs:pack('5f',*point)
                    for face in fs:pack('3H',*face)
    count=0
    for im in bpy.data.images:
        if not im.name.endswith(('_C.png','_M.png','_N.png')):continue
        dest=gear/Path(im.name).name
        if im.is_dirty or not im.packed_file:im.save(filepath=str(dest),save_copy=True)
        else:dest.write_bytes(bytes(im.packed_file.data))
        count+=1
    if count!=29:raise RuntimeError('Проверь текстуры. Найдено '+str(count)+' из 29.')
    msg='Экспорт готов • '+str(out)
    print(msg)
    if not bpy.app.background:bpy.context.window_manager.popup_menu(lambda self,c:self.layout.label(text=msg),title='Красная миля',icon='CHECKMARK')
if __name__=='__main__':
    if not bpy.data.filepath:raise RuntimeError('Сохрани копию сцены')
    export(Path(bpy.path.abspath('//'))/('RedMile-Band-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')))
