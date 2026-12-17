# Сборка из исходников

Сборка 0.10.0 рассчитана на Steam V3.5 b16. Понадобится локальная легальная установка 7 Days to Die или выделенного сервера. Скрипт только читает ссылки на сборки из этой установки. Все результаты пишутся внутри клона. Не выбирай каталог действующей игры в качестве рабочей папки.

## Быстрая пересборка на Windows и Linux

Нужны Python 3.10+ и Mono с `mcs` либо совместимый компилятор C# 7.2 для .NET Framework. В качестве опорных сборок используются установленные файлы игры и комплектный `0_TFP_Harmony`. Путь в `--game` обозначает каталог, содержащий `7DaysToDie_Data` или `7DaysToDieServer_Data`.

Скачай **RedMile-0.10.0-ModOnly.zip** из релиза той же версии и проверь его SHA-256. Вариант `--from-zip` берёт только авторские меши, их контрольные суммы и 37 карт материалов по фиксированному списку. Он не извлекает DLL из архива.

```sh
python3 build.py --game "/path/to/7 Days To Die" --from-zip "/path/to/RedMile-0.10.0-ModOnly.zip" --intro
python3 checks/check_assets.py
```

Пример для PowerShell с установленным Mono и командой `mcs` в PATH приведён ниже.

```powershell
py -3 build.py --game "D:\SteamLibrary\steamapps\common\7 Days To Die" --from-zip ".\RedMile-0.10.0-ModOnly.zip" --intro
py -3 checks\check_assets.py
```

Ключ `--compiler` позволяет явно указать путь к компилятору, а `--mono` задаёт среду исполнения, если вызывается `mcs.exe` напрямую. Код компилируется в управляемые библиотеки AnyCPU без отладочных символов. Для проверки на Linux использовался Mono. Обе DLL и работа с файлами прошли проверку в Wine Mono x64. Сборку и запуск игры в самой Windows предстоит проверить.

Используй чистую копию проекта. Скрипт не удаляет старые файлы из каталогов сборки.

Результат находится в `build/2-RedMile`. Перенеси этот каталог в тестовый `Mods` вместе с двумя [зависимостями](NOTICES.md). В папку необязательного клиентского модуля `build/4-RedMileIntro` положи `RedMile.webm` и `88.7.wav` из ZIP заставки либо собери их по [инструкции фильма](../film/README.md). Обе дорожки должны соответствовать одному монтажу.

## Генерация всех игровых ресурсов из кода

На Linux дополнительно нужны POSIX shell, g++ с C++17 и OpenMP, pkg-config, libpng, Cairo и DejaVu Sans. Генераторы используют параметрические поверхности, векторные маски и математический шум. Входных текстур не требуется.

```sh
python3 build.py --game "/path/to/7 Days To Die Dedicated Server" --packs --intro
python3 checks/check_assets.py
```

- Без `--from-zip` сборка запускает три генератора C++ и четыре программы Python для экипировки, тел бойцов, радистки и дальних моделей.
- `--packs` дополнительно создаёт `packs/HD` и `packs/UHD`. В состав пакета входит соответствующая папка под `2-RedMile`. Не распространяй каталог `packs/bin`.
- Карты с суффиксом `_C` хранят цвет, `_N` — нормали. В `_M` лежат металличность, шероховатость, высота и гладкость по каналам RGBA. В UHD крупные цветовые карты рассчитываются до 4096 × 4096. Нормали и свойства поверхности усредняются по четырём пробам на пиксель.
- При ручной замене ближних мешей старые дальние модели отключаются по суммам из `Distance.sha256`. Пересоздавать этот файл имеет смысл только для совпадающей пары моделей.

## Что где менять

| Путь | Назначение |
| --- | --- |
| `src/Squad.cs`, `Veterans.cs` | Действия группы и настройки боя для восьми классов. |
| `src/Training.cs` | Этап игры, семейства оружия, очки за урон и ранги. |
| `src/Outposts.cs`, `FortPlan.cs`, `FortSave.cs` | Поиск свободной площадки, ротация гарнизона, сохранение в мире. |
| `src/MapSites.cs`, `art/RebuildPoi.cs` | Расстановка префабов при генерации и отдельный экспортёр схем. |
| `src/Story*.cs` | Письмо, журнал, сигнал, Рада и путь к выходу. |
| `src/Team.cs`, `Wing.cs`, `War.cs`, `BloodMoon.cs` | Присяга, напарник, захваты и осады. |
| `src/Convoy*.cs`, `Patrol*.cs` | Дороги, транспорт, патрули и отслеживание грузов. |
| `src/Console.cs` | Единственная команда F1 и её подкоманды. |
| `src/Gear.cs`, `Pennants.cs` | Считывание мешей, крепления, шейдеры, смена уровня детализации и знаки. |
| `mod/2-RedMile/Config` | Собственные патчи XML и локализация RU/EN. |
| `mod/2-RedMile/Forts` | Схемы RMF1. Строки B задают координаты блока, имя и поворот, строки G задают позицию, класс и порог охраны. |
| `textures/`, `art/` | Материалы, персонажи, реквизит, экспорт и логотипы. |
| `film/`, `intro/` | Режиссура, анимация, звук, кодирование и плеер главного меню. |
| `guide/`, `checks/` | Сборка автономной страницы и проверки без файлов игры. |
| `inspection/` | Генератор локальной проверки контрольных сумм и журналов. |


## Изменение базы

В исходниках уже есть три готовых префаба. При изменении схемы отредактируй её RMF и проверь проходы возле рации и лестниц. Скомпилируй `art/RebuildPoi.cs` в отдельном локальном моде для редактора. После загрузки типов блоков вызови `RedMile.Artist.RebuildPoi.Export(root, kind)` с путём к каталогу собранного мода и номером от 0 до 2. Используй тестовый профиль без одноимённых пользовательских построек. Игра запишет файлы в `LocalPrefabs/POIs`. Перенеси соответствующие TTS, INS, NIM и XML в `mod/2-RedMile/Prefabs/POIs`. Проверь тег `redmile`, размеры, ориентацию и совпадение высоты с `MapSites` и `Outposts`. Сам экспортёр исключён из игрового DLL.

Создай новую карту и проверь все четыре поворота, включая отрицательные координаты. На старой карте те же планы используются для строительства в поле. Полевой и заранее размещённый варианты отличаются фундаментом. Позиции охраны, рации и ящиков должны совпасть относительно центра.

## Blender и вступление

Сначала создай материалы обычной сборкой без `--from-zip`. Для сцен использовался Blender 5.3.1 с Cycles. Скрипты можно вызывать из корня проекта.

```sh
sh textures/bg.sh --python ../art/studio.py
sh textures/bg.sh --python ../art/radio.py
sh textures/bg.sh --python ../art/dispatch.py
sh textures/bg.sh --python gallery.py
sh textures/bg.sh --python rivals.py
HQ=1 sh film/run.sh sets
```

[Рабочий процесс фильма](../film/README.md) описывает шрифты, синтез голоса, рендер, монтаж и контроль синхронизации. Для готовых файлов допустима сборка в один шаг.

```sh
python3 build.py --game "/path/to/7 Days To Die" --packs --intro --webm film/RedMile.webm --wav film/88.7.wav
```

## Руководство, контрольные суммы и проверки

`check_campaign.py` работает прямо в исходниках с Python 3.10+. Для остальных проверок нужен результат сборки. Команды в `guide` используют Node.js и Chromium. Для испытания пресетов на объединённых XML укажи свой каталог ConfigsDump тестового мира. Генератор CHECK использует собственные пакеты всех разрешений и готовое интро, а также размеры и SHA-256 пяти файлов локально установленных зависимостей. Он не копирует эти файлы.

```sh
python3 checks/check_campaign.py
python3 checks/check_campaign.py build/2-RedMile
python3 checks/check_assets.py
python3 guide/build.py
python3 inspection/build.py --mods "/path/to/Mods" --output inspection/CHECK.html
cd guide
node test_controls.js
python3 test_controls.py "/path/to/ConfigsDump"
node browser.mjs
```

Для публикации используй отдельные списки исходников и собственных файлов релиза. Не добавляй результаты выгрузки мира, зависимости, библиотеки игры, тестовые профили, сборки средств разработки, ключи, журналы или данные игроков. В публичный ZIP входят только авторские модули. [Условия](NOTICES.md).

## English quick reference

Use Python 3.10+ with a C# 7.2 compiler targeting the Mono runtime. `build.py` reads local game references. Pass a matching ModOnly archive with `--from-zip` for a quick rebuild. To regenerate the character assets omit that flag and install g++, OpenMP, libpng, Cairo, pkg-config and DejaVu Sans. Add `--packs` for HD and UHD. Pass `--intro --webm film/RedMile.webm --wav film/88.7.wav` to include both local movie files. Run the checks above before copying the mod into a test world.
