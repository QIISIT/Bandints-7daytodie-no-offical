<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/images/logo-light.svg">
  <img alt="Red Mile" src="docs/images/logo-light.svg" width="248">
</picture>

<h1>Red Mile · Bandits for 7 Days to Die</h1>

**A free, unofficial fan mod for Windows and Linux.**<br>
Two rival factions, eight combat roles and a voice repeating on 88.7.

**[Download](../../releases/latest)** · [Quick start](#quick-start) · [Console commands](docs/COMMANDS.en.md) · [Settings](#settings) · [Русский](README.md)

</div>

![Cashier and a breacher in Blender](docs/images/rivals.webp)

## Download

[![Release](https://img.shields.io/badge/release-v0.10.0-e8453c)](../../releases/latest)
[![Game](https://img.shields.io/badge/7_Days_to_Die-V3.5_b16-2ea043)](https://support.7daystodie.com/hc/en-us/articles/56506903868820-V3-5-0-Stable)
[![License](https://img.shields.io/badge/license-MIT-8957e5)](LICENSE.md)

Open **Assets** in the [latest release](../../releases/latest). Install **[SCore 3.5.11.1859](https://github.com/SphereII/SphereII.Mods/releases/tag/3.5.11.1859)** and **[NPCCore 3.5.02](https://7daystodiemods.com/mods/npccore)** separately. Use the ModOnly package for play. The automatic GitHub source archives are for developers.

| File | Contents |
| --- | --- |
| [RedMile-0.10.0-ModOnly.zip](../../releases/latest/download/RedMile-0.10.0-ModOnly.zip) | Core mod, characters, 37 material maps and three outpost designs. |
| [START.html](../../releases/latest/download/START.html) | Offline guide in Russian with console search and a world settings editor. |
| [CHECK.html](../../releases/latest/download/CHECK.html) | Local installation and log checker in Russian. |
| [HD 2K](../../releases/latest/download/RedMile-HD-2K.zip) | Optional client textures. |
| [UHD 4K](../../releases/latest/download/RedMile-UHD-4K.zip) | Maximum close-up detail. Works without the HD pack. |
| [In-game intro](../../releases/latest/download/RedMile-Intro-Mod.zip) | Optional player, 30-second prelude and stereo soundtrack. |
| [MP4](../../releases/latest/download/RedMile-Intro.mp4) | Replay, a 30-second short in Russian. Opens with flashes of lightning. |
| [Extreme](../../releases/latest/download/RedMile-Extreme.zip) | Optional high-intensity combat preset. |
| [SHA256SUMS.txt](../../releases/latest/download/SHA256SUMS.txt) | Release checksums. |

## Quick start

1. Close the game and back up the world. Generate a new random map to place the forts during world creation.
2. Install `0-SCore`, `0-XNPCCore` and `2-RedMile` side by side in a single `Mods` folder. Keep the stock `0_TFP_Harmony`. The optional client prologue uses `4-RedMileIntro`.
3. Start [V3.5 b16](https://support.7daystodie.com/hc/en-us/articles/56506903868820-V3-5-0-Stable) with Easy Anti-Cheat off and enemies enabled. When upgrading replace the mod folders in full. Old HD and UHD packs lack five maps.
4. Keep one backpack slot free. Read **Rada’s Letter** and accept the quest. Existing characters get a letter too.
5. Follow the blue signal to a radio room. Your allegiance and the crew currently holding the post will determine how easy it is to get inside.

[Installation and rollback](docs/INSTALL.md) · [Full F1 reference](docs/COMMANDS.en.md)

## Finding a post

Open **F1** in a loaded single-player world and run these commands one at a time.

```text
redmile posts
redmile tp
```

The first command lists posts and their coordinates. The second moves you to the approach of the nearest occupied post. You can also use `redmile tp 2` or, once you have a signal, `redmile tp rada`. On servers the default permission level is 0.

**If the list is empty**, step clear of trader and starter protection, find open ground and type `redmile found 0`. Stay there for 15 seconds, then check the list. Existing maps also support field construction through the radio and Rada’s quest.

| Command | Effect |
| --- | --- |
| `redmile help` | Show the command groups |
| `redmile rescue` | Show current objective, range and coordinates |
| `redmile join mile` / `redmile join breakers` | Join Red Mile or the Breakers |
| `redmile tp home` / `redmile tp enemy` | Travel to a friendly or hostile post |
| `redmile wing follow` | Recruit a partner at a friendly post |
| `redmile patrol truck` | Request a road crew where a clear route exists |
| `redmile drop intercept` | Send a crew to a real supply crate within 125 m |
| `redmile war raid` | Trigger a raid on an occupied post within 97 m |
| `redmile moon` / `redmile skills` | Inspect active sieges or combat proficiencies |

## Replay

![Rada at the radio in the film](docs/images/rada.webp)

Rada calls for help. A minute later the message repeats. Even the breath before her last words is exactly the same.

<details>
<summary>How to get Rada out</summary>

Crouch within two metres and keep a clear line of sight for five seconds. Clearing out the garrison lets you walk right up to her. Friendly guards will let you in. If the room was destroyed follow the fallback signal. Wait for confirmation, then move at least 45 m away. Three clicks confirm the extraction and a reward parcel goes to your backpack.

A full backpack delays delivery. The mod retries every three seconds. After your first delivery you can recover a lost or cancelled mission with `redmile rescue start`. Use `redmile letter` for the transcript.

</details>

## Who owns the road?

![Eight roles and faction colours in Blender](docs/images/lineup.webp)

Red Mile crews wear a red stripe. The Breakers use blue. Craft an oath with one sheet of paper, two cloth and a gang token. Give a follow order within 46 m of a friendly post. One companion can follow you, defend a position and fight alongside you. At a friendly post the same order regroups a partner left behind, keeping wounds and experience. A death or dismissal starts a five-minute recruitment cooldown.

| Roadblock | Relay | Vault 7 |
| :---: | :---: | :---: |
| ![Roadblock](docs/images/roadblock.png) | ![Relay](docs/images/relay.png) | ![Vault](docs/images/vault.png) |
| 3–5 fighters · 3 chests | 4–6 fighters · 4 chests | 5–7 fighters · 5 chests |

- **War.** Raiders need to kill the defenders and hold the yard for eight seconds. Survivors take over the post. Otherwise a cleared garrison can return after five game days while its sign survives.
- **Roads.** From level six you can encounter scouts on foot or a temporary 4×4. Crews dismount to engage. Patrol vehicles cannot be claimed.
- **Drops.** A crew may move to a real supply drop and cover it. The crate remains available to loot.
- **Blood Moons.** Each nearby active post draws a separate wave from the game’s horde tables. The player still gets their own wave. The attackers can switch targets if defenders fall. Previously visited remote garrisons resolve casualties at dawn, always keeping one survivor. This simulation leaves unloaded buildings and loot intact.
- **Training.** Enemies scale with game stage. Successful hits build practice with the weapon class in hand. Surviving guards retain their own skills between visits.

## Settings

[START.html](../../releases/latest/download/START.html) runs offline in a browser. Its Russian difficulty panel exports a separate `3-RedMileRules` modlet with controls for encounters, vehicles, drop interception, raids, siege caps and new map generation. Remove the modlet to restore defaults.

<details>
<summary>Which textures should I use for 1440p or 4K?</summary>

Screen resolution and texture sizes are independent. With mipmaps and four bytes per texel, the 37 maps would use about 144 MiB at standard size, 577 MiB for HD and 1,324 MiB for UHD, before the game’s own assets. Start with HD. UHD takes priority if both folders exist. The film is 1920×1080.

</details>

<details>
<summary>How do I control the intro?</summary>

Volume follows the game’s master setting. Menu music can be off. Press M to mute the film. Keep `88.7.wav` next to `RedMile.webm` in `4-RedMileIntro`. Skip with Esc, Enter, Space or a mouse click.

</details>

## Development and license

[Build instructions](docs/DEVELOPMENT.md) · [Test report in Russian](docs/TESTS.md) · [World design in Russian](docs/DESIGN.md) · [MIT](LICENSE.md) · [Notices](docs/NOTICES.md)

Red Mile is an independent fan project. The Fun Pimps did not develop, sponsor or endorse it. A legitimate game copy is required. MIT applies to original contributions only. The game, its trademarks and third-party projects retain their own terms.

[Modding forum](https://community.thefunpimps.com/forums/mods.27/) · [The Fun Pimps forum policy](https://community.thefunpimps.com/threads/tfp-official-modding-forum-policy.4189/) · [Game EULA](https://store.steampowered.com/eula/251570_eula_0?eulaLang=english)
