# Сборка из исходников

Сборка 0.9.0 рассчитана на Steam V3.5 b16. Понадобится локальная легальная установка 7 Days to Die или выделенного сервера. Скрипт только читает ссылки на сборки из этой установки. Все результаты пишутся внутри клона. Не выбирай каталог действующей игры в качестве рабочей папки.

## Быстрая пересборка на Windows и Linux

Нужны Python 3.10+ и Mono с `mcs` либо совместимый компилятор C# 7.2 для .NET Framework. В качестве опорных сборок используются установленные файлы игры и комплектный `0_TFP_Harmony`. Путь в `--game` обозначает каталог, содержащий `7DaysToDie_Data` или `7DaysToDieServer_Data`.

Скачай **RedMile-0.9.0-ModOnly.zip** из релиза той же версии и проверь его SHA-256. Вариант `--from-zip` берёт только авторские меши, их контрольные суммы и 32 карты материалов по фиксированному списку. Он не извлекает DLL из архива.

```sh
python3 build.py --game "/path/to/7 Days To Die" --from-zip "/path/to/RedMile-0.9.0-ModOnly.zip" --intro
python3 checks/check_assets.py
```

Пример для PowerShell с установленным Mono и командой `mcs` в PATH приведён ниже.

```powershell
py -3 build.py --game "D:\SteamLibrary\steamapps\common\7 Days To Die" --from-zip ".\RedMile-0.9.0-ModOnly.zip" --intro
py -3 checks\check_assets.py
```

Ключ `--compiler` позволяет явно указать путь к компилятору, а `--mono` задаёт среду исполнения, если вызывается `mcs.exe` напрямую. Код компилируется в управляемые библиотеки AnyCPU без отладочных символов. Для проверки на Linux использовался Mono. Сборка и запуск в Windows не проверялись.

Результат находится в `build/2-RedMile`. Перенеси этот каталог в тестовый `Mods` вместе с двумя [зависимостями](NOTICES.md). В папку необязательного клиентского модуля `build/4-RedMileIntro` положи `RedMile.webm` из ZIP заставки либо собери видео самостоятельно. Флаг `--webm` копирует готовый локальный файл при сборке с `--intro`.

## Генерация всех игровых ресурсов из кода

На Linux дополнительно нужны POSIX shell, g++ с C++17 и OpenMP, pkg-config, libpng, Cairo и DejaVu Sans. Генераторы используют параметрические поверхности, векторные маски и математический шум. Входных текстур не требуется.

```sh
python3 build.py --game "/path/to/7 Days To Die Dedicated Server" --packs --intro
python3 checks/check_assets.py
```

- Без `--from-zip` сборка запускает три генератора C++ и три программы Python для одежды, тел и моделей дальнего плана.
- `--packs` дополнительно создаёт `packs/HD` и `packs/UHD`. В состав пакета входит соответствующая папка под `2-RedMile`. Не распространяй каталог `packs/bin`.
- Карты с суффиксом `_C` хранят цвет, `_N` — нормали. В `_M` лежат металличность, шероховатость, высота и гладкость по каналам RGBA. В UHD крупные цветовые карты рассчитываются до 4096 × 4096. Нормали и свойства поверхности усредняются по четырём пробам на пиксель.
- При ручной замене ближних мешей старые дальние модели отключаются по суммам из `Distance.sha256`. Пересоздавать этот файл имеет смысл только для совпадающей пары моделей.

## Что где менять

| Путь | Назначение |
| --- | --- |
| `src/Squad.cs`, `Veterans.cs` | Действия группы и настройки боя для восьми классов. |
| `src/Training.cs` | Этап игры, семейства оружия, очки за урон и ранги. |
| `src/Outposts.cs`, `FortPlan.cs`, `FortSave.cs` | Поиск свободной площадки, ротация гарнизона, сохранение в мире. |
| `src/Gear.cs`, `Pennants.cs` | Считывание мешей, крепления, шейдеры, смена уровня детализации и знаки. |
| `mod/2-RedMile/Config` | Собственные патчи XML и локализация RU/EN. |
| `mod/2-RedMile/Forts` | Схемы RMF1. Строки B задают координаты блока, имя и поворот, строки G задают позицию, класс и порог охраны. |
| `textures/`, `art/` | Материалы, персонажи, реквизит, экспорт и логотипы. |
| `film/`, `intro/` | Режиссура, анимация, звук, кодирование и плеер главного меню. |
| `guide/`, `checks/` | Сборка автономной страницы и проверки без файлов игры. |

## Blender и ролик

Проверенная версия Blender 5.3.1. Скрипты для студии ищут карты в `textures/Materials` и `textures/Wayfinding`, которые создаёт полная генерация C++. Если ты начал с готовых моделей из ZIP, сначала выполни три скрипта `textures/make-textures.sh`, `textures/make-bodies.sh` и `textures/make-signs.sh` через `sh`. Вспомогательный запуск Blender использует отдельный локальный профиль в `bhome`. Для фильма нужны Open Sans Condensed ExtraBold и DejaVu Sans Mono Bold либо пути `FONT_TITLE` и `FONT_MONO`. На Linux запасной выбор выполняет fontconfig.

```sh
sh textures/bg.sh --python ../art/studio.py
sh textures/bg.sh --python ../art/radio.py
sh textures/bg.sh --python gallery.py
TEST=0 sh textures/bg.sh --python cast.py
HQ=1 sh film/run.sh sets
DAILIES="76 142 237 332 403 479 536 665" sh film/run.sh movie
```

Сцены и студийные рендеры будут в `artist`. Ручной экспорт из копии сцены выполняется из Object Mode через текстовый редактор Blender. Нажми <kbd>Alt</kbd> + <kbd>P</kbd> на встроенном скрипте экспорта. Сначала проверь новую папку экспорта отдельно.

Для звука установи NumPy в своё окружение Python. Для кодирования нужен FFmpeg с libx264, AAC, libvpx и libvorbis. Плеер использует [WebM с VP8 и Vorbis](https://docs.unity3d.com/2022.3/Documentation/Manual/VideoSources-FileCompatibility.html). Ролик содержит яркие вспышки.

```sh
MOVIE=1 SAVE_FILM=1 SAMPLES=24 HEIGHT=1080 sh film/run.sh movie
python3 film/sound.py
sh film/encode.sh
```

В фильме 720 кадров при 24 кадрах/с. Ключи `BEGIN` и `END` ограничивают диапазон рендера. Существующие кадры пропускаются. Прежде чем менять разрешение или свет, перенеси старый каталог `film/frames` в другое место. Новый MP4 появится в `film`, а WebM в `build/4-RedMileIntro`.

## Руководство и проверки

```sh
python3 guide/build.py
cd guide
node test_controls.js
node browser.mjs
```

Для проверки в браузере нужны Node.js 22+ и Chromium. Путь можно задать переменной `CHROMIUM`. Дополнительный тест с lxml принимает локальный каталог итоговых конфигураций тестового мира. Запусти `python3 test_controls.py "/path/to/ConfigsDump"` из `guide`. Не добавляй файлы мира в репозиторий.

## English quick reference

Use Python 3.10+ and a Mono C# 7.2 compiler. The first command above builds both DLLs using only local game references and reuses the original Red Mile art from a matching ModOnly archive. Run `checks/check_assets.py` on the result. Omit `--from-zip` to regenerate the art with g++, Cairo, libpng, pkg-config and DejaVu Sans. Add `--packs` for HD and UHD. The optional intro requires a separate WebM. The Blender, NumPy and FFmpeg commands above reproduce the short film. Keep game files, build outputs, credentials and saves outside version control.
