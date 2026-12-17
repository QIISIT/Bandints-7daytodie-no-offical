# Red Mile · F1 quick reference

Open F1 in a loaded world. The mod registers one command, `redmile`. It runs on the host at permission level 0 by default. Ordinary players use letters, pledges and orders instead. Commands that act on a character need a living player. Teleport only moves the caller and uses the game’s ground-level placement about 39 metres from the centre. Check the surroundings before moving.

**Quick route** — run `redmile posts`, then `redmile tp`. If the list is empty, leave the trader area and beginner protection, dismount, stand in a large flat clearing and run `redmile found 0`. Hold still for 15 seconds and check the list again. If necessary move at least 100 m. This is a survey, so water, protected land, buildings, steep slopes and trees can block placement. Back up a save before adding a post.

## Map and travel

| Command | Effect |
| --- | --- |
| `redmile posts` | List outposts, ownership, roster and relief timer, with a vanilla tp command per row. |
| `redmile tp` | Go to the approach of the nearest defended post. |
| `redmile tp 2` | Visit post 2 even if cleared. Replace 2 with any listed id. |
| `redmile tp home` | Go to the nearest defended friendly post after pledging. |
| `redmile tp enemy` | Go to the nearest hostile post. Both sides are hostile to a loner. |
| `redmile tp rada` | Go to the approach of the post in Rada’s active signal. |
| `redmile found` | Survey clear ground near the caller for a Roadblock, the same as found 0. |
| `redmile found 1` | Survey a site for the Relay. |
| `redmile found 2` | Survey a site for Vault No. 7. Allow up to 15 seconds. |

## Rada’s signal

| Command | Effect |
| --- | --- |
| `redmile letter` | Read the letter text and recovery hint without consuming an item. |
| `redmile rescue` | Show objective, coordinates and distance or explain why the signal is missing. |
| `redmile rescue start` | Resume after losing the letter or cancelling the quest. Requires initial delivery. |

## Allegiance and companion

| Command | Effect |
| --- | --- |
| `redmile faction` | Check membership, companion health and orders. |
| `redmile join mile` | Pledge to Red Mile. You can leave after 180 seconds. |
| `redmile join breakers` | Pledge to the Breakers. Leave your current crew first. |
| `redmile leave` | Leave the crew, dismiss the companion and wait 180 seconds to pledge again. |
| `redmile wing` | See companion status. Accepts status as well. |
| `redmile wing follow` | Recruit one companion within 46 m of an active friendly post or resume following. A repeated order at a friendly post can bring back a partner left behind, with the same health and skills. |
| `redmile wing hold` | Order the companion to hold position. |
| `redmile wing dismiss` | Dismiss the companion. It takes 300 seconds to replace a dead or dismissed member. |

## Patrols, drops and conflict

| Command | Effect |
| --- | --- |
| `redmile patrol` | Show patrol statistics and routes. Accepts status. |
| `redmile patrol foot` | Try to deploy a foot patrol near the caller. |
| `redmile patrol truck` | Request a 4×4 crew. Needs clear drivable ground and a free vehicle slot. |
| `redmile patrol stop` | Recall temporary patrols world-wide. Automatic patrols remain enabled. |
| `redmile drop` | Show loaded crates and interception statistics. Accepts status. |
| `redmile drop intercept` | Request an interception at an intact vanilla supply drop within 125 m. No new crate is created. |
| `redmile war` | Check raids and captures. Accepts status. |
| `redmile war raid` | Call a raid on the nearest occupied base within 97 m, with 12 seconds of warning. |
| `redmile moon` | Inspect sieges, dispatched zombies, fallen bases and limits. Leaves the calendar unchanged. |

## Diagnostics

| Command | Effect |
| --- | --- |
| `redmile help` | Show all subcommands. |
| `redmile status` | Show version, AI level, encounters and generated bases. The bare redmile command is equivalent. |
| `redmile skills` | Show HP, held weapon, tier, skill ranks and hits for living fighters in loaded areas. |

## Built-in game tools

These commands belong to 7 Days to Die. They require their normal game permissions. Use one per line.

- `tp X -1 Z` uses signed coordinates. Copy a complete command from `redmile posts`. Never reuse coordinates from a different seed.
- `buff rmScan` sends an intercept request. The craftable radio is `giveself rmIntel`.
- `giveself rmLetter` supplies a spare letter. `giveself rmCall` and `giveself rmBlack` give you the two encounter notes.
- `giveself rmPledgeMile`, `giveself rmPledgeBreakers`, `giveself rmRelease`, `giveself rmFollow`, `giveself rmHold`, `giveself rmDismiss` give paper orders. Use the item after receiving it.
- `giveself rmMap`, `giveself rmTag`, `giveself rmBeacon` and `giveself rmCache` supply a camp map, a token, a signal fire and a reward parcel.
