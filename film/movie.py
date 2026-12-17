"""POVTOR / 30-second playable prologue, 24 fps. See film/README.md."""
from pathlib import Path

D = Path(__file__).resolve().parent

def load_module(name):
    path = D / (name + '.py')
    exec(compile(path.read_text(encoding='utf-8'), str(path), 'exec'), globals())

for name in ('start', 'buildings', 'foliage', 'motion'):
    load_module(name)

sc.name = 'ПОВТОР   /   Красная миля'
sc.frame_start, sc.frame_end = 1, 720
sc.render.fps, sc.render.fps_base = 24, 1
sc.view_settings.exposure = -.12
sc.render.image_settings.compression = 18
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = .42
sc.render.dither_intensity = 1.
sc.cycles.max_bounces = 5
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.adaptive_threshold = .018
sc.cycles.sample_clamp_indirect = 3.5
bg.inputs['Color'].default_value = (.105,.292,.465,1)
bg.inputs['Strength'].default_value = .18
optics()
filmstock()

# A full project contains all the sound stages. Individual renders can omit
# stages outside the current cut, saving VRAM on machines with small GPUs.
island = set(os.getenv('SETS', 'ABCD'))
assert island and island <= set('ABCD')
if os.getenv('SAVE_FILM'):
    assert island == set('ABCD'), 'Pack the complete edit, with SETS=ABCD.'
gates, booth, control, hatch, shelter, logo = [V((v, 0, 0)) for v in (0,75,94,123,147,175)]
cameras = collection('00    /    ОПТИКА')
if 'A' in island:
    load_module('world')
if island & set('BC'):
    load_module('staging')
if 'D' in island:
    load_module('inserts')
load_module('edit')
