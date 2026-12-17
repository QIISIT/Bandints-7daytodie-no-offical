"""Run in a packed RedMile-Intro.blend. Swap only the game maps.
Compares the same shot under the same camera and lighting at native display sizes."""
import os,bpy as b
from pathlib import Path
root=Path(__file__).resolve().parent.parent
packs=Path(os.getenv("PACKS_DIR",str(root/"packs")))
out=Path(os.getenv("POSTER_DIR",str(root/"artist")))
out.mkdir(parents=True,exist_ok=True)
sc=b.context.scene
repeat=sc.name.startswith("ПОВТОР")
sc.render.use_overwrite=True
sc.render.use_motion_blur=False
sc.render.resolution_percentage=100
sc.render.use_persistent_data=False
sc.render.image_settings.compression=59
sc.cycles.samples=28;sc.cycles.adaptive_threshold=.023
sc.frame_set(int(os.getenv('POSTER_FRAME','327' if repeat else '536')))
prefs=b.context.preferences.addons['cycles'].preferences
prefs.refresh_devices()
if any(d.type=='OPTIX' for d in prefs.devices):
    prefs.compute_device_type='OPTIX'
    for d in prefs.devices:d.use=d.type=='OPTIX'
    sc.cycles.device='GPU';sc.cycles.denoiser='OPTIX'
initial_lens=sc.camera.data.lens
for i,mode in enumerate(['HD','UHD']):
    if os.getenv('POSTER_ONLY',mode)!=mode:continue
    height=[1440,2160][i]
    sc.render.resolution_x=height*16//9;sc.render.resolution_y=height
    used=set()
    for mat in b.data.materials:
        if mat.node_tree is None:continue
        for node in mat.node_tree.nodes:
            if node.type!='TEX_IMAGE' or node.image is None:continue
            path=packs/mode/Path(node.image.filepath).name
            if not path.exists():continue
            img=b.data.images.load(str(path),check_existing=True)
            img.colorspace_settings.name='sRGB' if path.name.endswith('_C.png') else 'Non-Color'
            img.alpha_mode='CHANNEL_PACKED'
            node.image=img
            used.add(path.name)
    print('POSTER',mode,sc.frame_current,sc.camera.name,len(used),'maps',flush=True)
    assert len(used)==32
    sc.render.filepath=str(out/('RedMile-'+mode+'.png'))
    if os.getenv("BANNER"):
        from mathutils import Vector
        cam=sc.camera
        if repeat:
            # Preserve the selected shot, backing off just enough for the
            # wider crop. The focal length is constant in each shot.
            cam.data.lens=initial_lens*.86
        else:
            cam.animation_data_clear();cam.data.animation_data_clear()
            cam.location=(-.082,-11.95,1.294)
            dest=Vector((.025,-8.155,1.281))
            cam.rotation_mode='QUATERNION'
            cam.rotation_quaternion=(dest-cam.location).to_track_quat('-Z','Y')
            cam.data.dof.focus_distance=(dest-cam.location).length
            cam.data.dof.aperture_fstop=3.31
            cam.data.lens=49.7
        sc.render.resolution_x=1632;sc.render.resolution_y=763
        sc.cycles.samples=36
        sc.render.filepath=str(out/'screenshot.png')
    b.ops.render.render(write_still=True)
