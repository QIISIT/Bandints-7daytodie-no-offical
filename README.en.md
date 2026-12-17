<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/images/logo-light.svg">
  <img alt="Red Mile" src="docs/images/logo-light.svg" width="248">
</picture>

<h1>Red Mile · Bandits for 7 Days to Die</h1>

**A free, unofficial fan mod for Windows and Linux.**<br>
Eight fighters, three fortified outposts, roadside ambushes and raids on your base.

**[Download](../../releases/latest)** · [Quick start](#quick-start) · [FAQ](#faq) · [Русский](README.md)

</div>

![The Cashier and the crew at the gate, rendered in Blender](docs/images/screenshot.png)

## Download

[![Release](https://img.shields.io/badge/release-v0.9.0-e8453c)](../../releases/latest)
[![Game](https://img.shields.io/badge/7_Days_to_Die-V3.5_b16-2ea043)](https://support.7daystodie.com/hc/en-us/articles/56506903868820-V3-5-0-Stable)
[![License](https://img.shields.io/badge/license-MIT-8957e5)](LICENSE.md)

Open **Assets** in the [latest release](../../releases/latest). Install **[SCore 3.5.11.1859](https://github.com/SphereII/SphereII.Mods/releases/tag/3.5.11.1859)** and **[NPCCore 3.5.02](https://7daystodiemods.com/mods/npccore)** separately. Use the ModOnly package for play. The automatic GitHub source archives are for developers.

| File | Contents |
| --- | --- |
| [RedMile-0.9.0-ModOnly.zip](../../releases/latest/download/RedMile-0.9.0-ModOnly.zip) | The complete Red Mile folder for either OS, including standard textures and outposts. |
| [START.html](../../releases/latest/download/START.html) | Russian offline guide and difficulty editor. Open locally in a browser. |
| [HD 2K](../../releases/latest/download/RedMile-HD-2K.zip) or [UHD 4K](../../releases/latest/download/RedMile-UHD-4K.zip) | Optional client-side texture packs. Pick one or keep the standard artwork. |
| [In-game intro](../../releases/latest/download/RedMile-Intro-Mod.zip) · [Watch MP4](../../releases/latest/download/RedMile-Intro.mp4) | A 30-second short film with muzzle flashes and gunfire. |
| [SHA256SUMS.txt](../../releases/latest/download/SHA256SUMS.txt) | Checksums of all six downloads. |

## Quick start

1. Create a test world or back up your saves. Outposts place persistent custom blocks.
2. Extract the two dependencies and the mod under a single `Mods` folder. Look for three siblings named `0-SCore`, `0-XNPCCore` and `2-RedMile`. Retain the game-supplied `0_TFP_Harmony`.
3. Start [V3.5 b16](https://support.7daystodie.com/hc/en-us/articles/56506903868820-V3-5-0-Stable) with Easy Anti-Cheat disabled for modded play and enemy spawning enabled.
4. Craft a **Decoy call** with 3 paper, 1 electrical part and 5 scrap iron.
5. Leave trader protection and the beginner safe zone. Read the note outdoors, on foot. You have eight seconds before the Runner and the Lookout arrive.

| System | Mod location |
| --- | --- |
| **Windows** | `%APPDATA%\7DaysToDie\Mods` or the game's own `Mods` folder. |
| **Linux** | `~/.local/share/7DaysToDie/Mods` or the game's own `Mods` folder. Paths are case sensitive. For Proton, use the latter. |
| **Server** | Use the same gameplay mods and rules on all machines. Set `EACEnabled` to `false`. |

## Who owns the road?

A sentry spots you. A second fighter gets your last known position and starts looking for a way around the wall. Break contact, draw zombies into their yard and slip through the back entrance while the crew fights the horde.

| Toll gate | Relay station | Vault no. 7 |
| :---: | :---: | :---: |
| ![Toll gate](docs/images/roadblock.png) | ![Relay station](docs/images/relay.png) | ![Vault](docs/images/vault.png) |
| 3–5 guards · 3 chests | 4–6 guards · 4 chests | 5–7 guards · 5 chests |

The automatic search for sites starts at player level 4. The **Red Mile intercept** works earlier. Use one in open country to find a garrison. Loot ammo, medical supplies, tools and the takings. Leave the gate sign intact and a replacement crew may arrive in five in-game days. Take it down to stop reinforcements.

Save a tag for a camp map or collect four for a confrontation with the Cashier. If the gang has marked you, place a **Red Mile beacon** to trigger a two-wave attack near your base.

## Options

- **Combat and patrols.** The default uses the highest skill setting, Aces. The offline editor supports patrol density, ambush chance, recovery time and outpost settings. It generates a separate `3-RedMileRules` folder. Removing it restores the defaults.
- **Textures.** Extract the desired pack into `Mods` and merge `2-RedMile`. To revert, remove only its `HD` or `UHD` subfolder.
- **Intro.** Extract the optional `4-RedMileIntro` folder to the client. Press <kbd>Space</kbd>, <kbd>Esc</kbd>, <kbd>Enter</kbd> or click to skip. Remove this folder to disable it.

## FAQ

<details>
<summary><strong>Do bandits improve with their weapons?</strong></summary>

Yes. The nearby player's or party's game stage gives the fighter a starting proficiency. Hits against players and zombies track blades, clubs, SMGs, shotguns, rifles and automatic rifles separately. Training awards ranks at 3, 9, 19, 34 and 54 hits. Shotgun pellets count once per blast. Specialization and practice together cap at rank 5. Surviving guards keep their training across restarts.

</details>

<details>
<summary><strong>Can I test the encounters immediately?</strong></summary>

In a test world, open <kbd>F1</kbd> and enter `giveself rmCall` for the decoy or `giveself rmIntel` for the receiver. Then use the item. Server administrators can run `redmile status`, `redmile skills` and `redmile posts`.

</details>

<details>
<summary><strong>Which textures should I use at 1440p or 4K?</strong></summary>

Any set works independently of the display resolution. At four bytes per pixel with mipmaps, the 32 maps need an estimated 127 MiB for Standard, 508 MiB for HD or 1102 MiB for UHD. These estimates exclude the rest of the game. Mesh detail adjusts to the projected size of a fighter and switches back to full detail when scoped.

</details>

<details>
<summary><strong>What was tested?</strong></summary>

The mod was exercised on a Linux V3.5 b16 dedicated server in Navezgane with simulated player actions. Windows, graphical clients, playback in the main menu and multiplayer with real clients still need testing. The illustrations and film use original Blender scenes. Lighting, weapons and animation in the game depend on the engine and installed mods.

</details>

<details>
<summary><strong>How do I uninstall?</strong></summary>

Close the game and the server. Remove the mod and its optional folders. Keep any dependencies needed elsewhere. Restore the save made before installation, since a world with outposts references custom blocks.

</details>

## Development and license

[Build instructions](docs/DEVELOPMENT.md) · [Test report in Russian](docs/TESTS.md) · [MIT](LICENSE.md) · [Notices](docs/NOTICES.md)

Red Mile is an independent fan project. The Fun Pimps did not develop, sponsor or endorse it. A legitimate game copy is required. MIT applies to original contributions only. The game, its trademarks and third-party projects retain their own terms.

[Modding forum](https://community.thefunpimps.com/forums/mods.27/) · [The Fun Pimps forum policy](https://community.thefunpimps.com/threads/tfp-official-modding-forum-policy.4189/) · [Game EULA](https://store.steampowered.com/eula/251570_eula_0?eulaLang=english)
