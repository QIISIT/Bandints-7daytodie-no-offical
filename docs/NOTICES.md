# Права и происхождение материалов

**«Красная миля» — бесплатный неофициальный фанатский мод для 7 Days to Die.** Он создан независимо от The Fun Pimps. Для игры требуется легальная копия 7 Days to Die. Мод распространяется без платного доступа, рекламы, подписок и пожертвований.

[MIT](../LICENSE.md) относится к оригинальному коду, данным, документации и графике этого проекта в пределах прав авторов. Название игры, товарные знаки и сторонние материалы принадлежат соответствующим правообладателям. MIT не даёт прав на саму игру, сервер, библиотеки движка, сторонние моды или их ресурсы. Требования правообладателей продолжают действовать.

## Что поставляется

- В Git лежат написанные для мода C#, патчи XML, строки локализации, схемы построек, исходники материалов, моделей и анимации, генератор звука, руководство и иллюстрации.
- Файлы игрового движка и сервера, дампы конфигураций, декомпилированный код, исходники сторонних модов, карты мира и сохранения в проект не входят. Имена типов, предметов и блоков в патчах служат для совместимости.
- Три оригинальных префаба формируются из планов `Forts/Post*.rmf` через API редактора. Файлы форматов TTS, INS и NIM описывают наши постройки. Чужие схемы зданий в проект не копировались.
- В релизе дополнительно есть собранные библиотеки самого мода, его модели, текстуры и ролик. Мод подключается к локальной установке через штатную загрузку модов и комплектный Harmony. Тестовая среда в релиз не входит.
- Узоры ткани, металл, эмаль и знаки создаются процедурно. Предметы и демонстрационные сцены смоделированы в Blender. Концептуальные референсы не входят в игровые файлы. Музыка и шумы созданы кодом.
- Русский голос Рады создан локально в [Qwen3-TTS VoiceDesign](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign) по описанию вымышленного персонажа без клонирования чьей-либо речи. В проект включён подготовленный синтетический дубль. Веса модели и средства синтеза в комплект не входят. Также написан альтернативный формантный синтезатор.
- Используемые при рендере шрифты устанавливаются отдельно. В репозитории нет файлов шрифтов. Используются [Open Sans](https://github.com/googlefonts/opensans) и [DejaVu](https://dejavu-fonts.github.io/). Подробности в [рабочем процессе фильма](../film/README.md).

## Где узнать условия

- [Соглашение 7 Days to Die в Steam](https://store.steampowered.com/eula/251570_eula_0?eulaLang=english)
- [Правила публикации модов The Fun Pimps](https://community.thefunpimps.com/threads/tfp-official-modding-forum-policy.4189/) и [форум модификаций](https://community.thefunpimps.com/forums/mods.27/)
- [SCore от SphereII](https://github.com/SphereII/SphereII.Mods/releases/tag/3.5.11.1859) и [NPCCore](https://7daystodiemods.com/mods/npccore) устанавливаются отдельно, со своими условиями и уведомлениями. Эти проекты обеспечивают основу поведения NPC, использование оружия, поиск пути и анимацию.
- [Обновление V3.5.0 Stable](https://support.7daystodie.com/hc/en-us/articles/56506903868820-V3-5-0-Stable)

## English

Red Mile is a free, unofficial fan mod. The Fun Pimps did not create, sponsor or endorse it. A legitimate copy of 7 Days to Die is required. The MIT license covers the project's own contributions only. The game, trademarks, development tools and dependencies retain their own rights and terms. The operator’s voice was generated locally with Qwen3-TTS VoiceDesign from a fictional character description. No speaker recording or voice cloning was used. The public source tree and releases contain no game binaries, game assets, decompiled game code or third-party core mods. See the terms and original download pages linked above.
