# Красная миля 0.9.0

Бесплатный неофициальный фанатский мод для **7 Days to Die V3.5 b16**. Нужна собственная копия игры в Steam. Для первой проверки выбери новый мир. Перед подключением к существующему миру сделай резервную копию сохранения.

## Установка

1. Закрой игру и сервер. Открой в Steam локальную папку игры. Выбери один каталог `Mods` для всех трёх модов. Сохрани штатный `0_TFP_Harmony`. Можно использовать каталог профиля `%APPDATA%\7DaysToDie\Mods` в Windows или `~/.local/share/7DaysToDie/Mods` в Linux. Для Proton проще каталог игры.
2. Распакуй туда содержимое ZIP. Папки должны быть соседними. В варианте `ModOnly` есть только сама «Красная миля». Установи отдельно [SCore 3.5.11.1859](https://github.com/SphereII/SphereII.Mods/releases/tag/3.5.11.1859) и [NPCCore 3.5.02](https://7daystodiemods.com/mods/npccore). Если эти версии уже стоят, второй раз их добавлять не нужно.
3. Отключи Easy Anti-Cheat в лаунчере для игры с модами. Для своего сервера укажи `EACEnabled` со значением `false`. Основные моды и их версии должны совпадать у хоста, сервера и каждого игрока. Пакет текстур и заставка устанавливаются по желанию у каждого игрока.
4. Включи появление врагов в мире. Отойди от торговца, выйди из-под защиты новичка. На открытом месте прочитай «Ложный вызов». Дозор придёт через восемь секунд.

```text
Mods/
  0-SCore/ModInfo.xml
  0-XNPCCore/ModInfo.xml
  2-RedMile/ModInfo.xml
  2-RedMile/RedMile.dll
  2-RedMile/Config/
  2-RedMile/Forts/
  2-RedMile/Gear/
  2-RedMile/UIAtlases/
```

Для первой встречи нужны три листа бумаги, одна электрическая деталь и пять единиц железного лома. Тестовая команда в консоли <kbd>F1</kbd> — `giveself rmCall`. Для поиска постоянной базы есть приёмник `giveself rmIntel`. Статистика для администратора доступна по командам `redmile status`, `redmile posts` и `redmile skills`.

## Внешний вид

Основной архив уже содержит костюмы, модели и знаки. Варианты HD и UHD меняют только детализацию. Распакуй выбранный ZIP текстур в `Mods` и разреши объединение папок. Проверь наличие `2-RedMile/HD/Mile_C.png` или `2-RedMile/UHD/Mile_C.png`. Для возврата к стандартному виду убери дополнительную папку при закрытой игре.

Для заставки распакуй `RedMile-Intro-Mod.zip` в клиентскую папку `Mods`. Пропустить можно пробелом, Esc, Enter или щелчком мыши. Яркие вспышки и звуки выстрелов. Для отключения убери только `4-RedMileIntro`.

## Настройки и удаление

Открой `START.html` из релиза в браузере. Раздел «Сложность» сохранит отдельный ZIP с изменениями, которые можно распаковать в `Mods`. Для сброса убери `3-RedMileRules`. Профиль «Ассы» для навыка бандитов выбран по умолчанию.

Постоянные заставы записывают собственные блоки в мир. Для полного удаления закрой игру, убери добавленные каталоги и верни резервную копию, сделанную до установки. Сохраняй уже нужные другим модам версии зависимостей.

## English

Install the three folders above directly under one `Mods` directory. Retain the game's own Harmony folder. Install the same gameplay mods on host and clients. Back up the world, disable Easy Anti-Cheat for modded play, then start a new V3.5 b16 world with enemy spawning enabled. Use `giveself rmCall` outside trader and starter protection. Texture packs and the optional intro are client-side. Restore the original save when uninstalling, since custom blocks persist in the world.
