"""Красная миля. Запуск вручную в Blender через Scripting → Run Script.
Создаёт 6 PNG по 160×160 в папке ItemIconAtlas рядом с .blend.
Обновляет файлы с теми же именами в этой папке. Игровые файлы не трогает.
"""
from pathlib import Path
import bpy
from mathutils import Vector

names = ("rmTag", "rmCall", "rmBlack", "rmCache", "rmMap", "rmBeacon")
scene = bpy.context.scene
if not bpy.data.filepath:
    raise RuntimeError("Сначала сохрани .blend в отдельную папку.")
output = Path(bpy.path.abspath("//")) / "ItemIconAtlas"
output.mkdir(exist_ok=True)
props = {key: next(c for c in scene.collection.children
                   if c.name.startswith(key + " • ")) for key in names}
floor = scene.objects["Подложка для витрины"]
camera = scene.objects["Иконки • 160 px"]
r = scene.render
old = (r.filepath, r.resolution_x, r.resolution_y, r.resolution_percentage,
       r.film_transparent, r.image_settings.file_format, r.image_settings.color_mode,
       r.image_settings.color_depth, r.use_file_extension, r.use_border,
       r.pixel_aspect_x, r.pixel_aspect_y)
old_camera = scene.camera, camera.location.copy(), camera.data.ortho_scale
states = [(o, o.hide_render) for o in list(props.values()) + [floor]]
try:
    floor.hide_render = True
    r.resolution_x = r.resolution_y = 160
    r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1.0
    r.film_transparent = r.use_file_extension = True
    r.use_border = False
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.color_depth = "8"
    scene.camera = camera
    for key, group in props.items():
        for part in props.values():
            part.hide_render = part != group
        bpy.context.view_layer.update()
        points = [o.matrix_world @ Vector(p) for o in group.all_objects
                  if not o.hide_render and o.type in {"MESH", "CURVE", "FONT"}
                  for p in o.bound_box]
        if not points:
            raise RuntimeError("Нет объектов для рендера в " + group.name)
        xs, ys, zs = zip(*points)
        camera.location = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 10)
        camera.data.ortho_scale = max(max(xs) - min(xs), max(ys) - min(ys)) * 1.1
        r.filepath = str(output / (key + ".png"))
        bpy.ops.render.render(write_still=True)
        print("Готово", r.filepath)
finally:
    for element, hidden in states:
        element.hide_render = hidden
    scene.camera, camera.location, camera.data.ortho_scale = old_camera
    (r.filepath, r.resolution_x, r.resolution_y, r.resolution_percentage,
     r.film_transparent, r.image_settings.file_format, r.image_settings.color_mode,
     r.image_settings.color_depth, r.use_file_extension, r.use_border,
     r.pixel_aspect_x, r.pixel_aspect_y) = old
