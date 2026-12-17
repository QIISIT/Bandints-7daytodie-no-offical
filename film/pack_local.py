"""Pack the editable scene after constructing the complete shot list."""
import hashlib
import wave

def pack_film():
    mix_path=film/'88.7.wav'
    with wave.open(str(mix_path),'rb') as audio:
        assert (audio.getnchannels(),audio.getsampwidth(),audio.getframerate(),audio.getnframes())==(2,2,48000,1440000)
    assert len(sc.timeline_markers)==12 and all(m.camera for m in sc.timeline_markers)
    seq=sc.sequence_editor or sc.sequence_editor_create()
    # The sequencer also keeps a private source directory. Feed it a
    # relative name, then resolve the sample temporarily for packing.
    track=seq.strips.new_sound('Повтор   /   88,7 МГц',os.path.relpath(mix_path),1,1)
    track.sound.filepath=str(mix_path)
    track.volume=1.
    sc.sync_mode='AUDIO_SYNC'
    sc.render.use_sequencer=False
    sc.render.use_overwrite=False
    sc.render.filepath='//RedMile-Frames/'
    sc.render.use_persistent_data=False
    sc.frame_set(1)
    for screen in b.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=='FILE_BROWSER' and space.params:
                    space.params.directory=b'//'
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.overlay.show_overlays=False
                view.region_3d.view_perspective='CAMERA'
                view.region_3d.view_camera_zoom=7
                view.shading.color_type='MATERIAL'
                view.shading.type='SOLID'
                view.clip_end=650
                view.clip_start=.001
            if area.type=='DOPESHEET_EDITOR':
                area.spaces.active.show_markers=True
    info=b.data.texts.new('01   Повтор.txt')
    info.write("""ПОВТОР   /   Красная миля
Неофициальный фанатский мод для 7 Days to Die
720 кадров · 30 секунд · 24 кадра в секунду · 1920 × 1080

Пробел запускает просмотр в окне сцены. На тяжёлых кадрах синхронизация
по звуку может пропускать изображение. Для материалов выбери Material
Preview или Rendered. Клавиша F12 запускает рендер одного кадра.

Маркеры переключают камеры автоматически. В коллекции 00 находится оптика.
Каждая съёмочная площадка собрана отдельно. Движения камер, глаз, рук,
клавиш и катушек записаны ключами, которые можно править в Dope Sheet.

""")
    for m in sorted(sc.timeline_markers,key=lambda m:m.frame):
        info.write('%03d    %s\n'%(m.frame,m.name))
    info.write("""
В разделе Video Sequencer лежит стереомикс 48 кГц. Переключатель
Sequencer при рендере выключен, чтобы звуковая дорожка не закрывала
изображение. Карты материалов, шрифты и звук упакованы в этот файл.

Субтитры сохранены в текстовом блоке dialogue.ass. Для выпускного MP4
и игрового WebM их накладывает FFmpeg при кодировании вместе с плавным
входом и выходом из чёрного. Скрипт сборки находится в film/encode.sh.
""")
    subs=b.data.texts.new('dialogue.ass')
    subs.write((film/'dialogue.ass').read_text(encoding='utf-8'))
    b.context.preferences.filepaths.save_version=0
    b.ops.file.pack_all()
    assert track.frame_final_duration==720 and track.sound.packed_file
    assert hashlib.sha256(track.sound.packed_file.data).digest()==hashlib.sha256(mix_path.read_bytes()).digest()
    count=0
    for img in b.data.images:
        if img.source!='FILE' or img.type!='IMAGE':continue
        if not img.filepath:continue
        assert img.packed_file, img.name
        name=Path(img.filepath).name
        img.filepath='//'+('Wayfinding/' if name.startswith('Signs_') else 'Materials/')+name
        for packed in img.packed_files:
            if not packed.is_property_readonly('filepath'):packed.filepath=img.filepath
        count+=1
    for font in b.data.fonts:
        if font.packed_file:font.filepath='//Fonts/'+Path(font.filepath).name
    track.sound.filepath='//88.7.wav'
    assert count>=32, count
    dst=art/'RedMile-Intro.blend'
    b.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
    print('PACKED',dst.name,len(sc.objects),'objects,',len(sc.timeline_markers),'cuts,',count,'maps,',track.frame_final_duration,'sound frames',flush=True)
    sc.render.use_persistent_data=True

pack_film()
