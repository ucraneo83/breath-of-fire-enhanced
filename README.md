# Breath of Fire I & II - Enhanced

Two patches in source form for the Super Nintendo games **Breath of Fire** and **Breath of Fire II**. Pictures and sound stay those of
the SNES; balance and comfort come from the Game Boy Advance versions; the English scripts are those of two fan projects.

**This repository holds source code only.** There is no ROM in it, no ready patch, no text and no pictures of the games, and nothing of
the two fan scripts. You build the games from your own files.

## AI disclosure

What this project adds was written with Claude, an AI model from Anthropic, under the maintainer's supervision.

## What is new

| | Breath of Fire | Breath of Fire II |
|---|---|---|
| Balance of the GBA version | bosses and story battles have a quarter less HP and defence; 12 safe checks instead of 8 after a battle on the world map; the P.Bug poisons less often | EXP x 2, zenny x 3, half the encounters, 12 safe checks instead of 4 after a battle |
| Dash | hold B, or always (option "Dash: Auto") | the same, also in the air |
| Quick Save | from the menu, in a place of its own; used once | the same |
| Shops | an arrow and the difference to what is worn, under each hero who can wear the thing | the same |
| Things only the GBA version has | S.Arms, S.Armor, S.Shld, S.Helm as rare finds; the two notes can be read | Marlin, two beans, three Soul pieces: rare finds and one shop |
| Battle window | as on the SNES | faces and HP / AP bars, made from your own GBA ROM |
| Script | "War of the Goddess" by FlamePurge | retranslation by Ryusui and d4s |

In scenes everybody moves exactly as on the SNES, also with B held.

## State

Not finished: a play test by hand is still to come. What was done so far, by script in the snes9x core:

- Both games were played from New Game to all their endings, in stages: each stage goes on from a saved state of the one before, over builds 11 to 13
  of the first game and 12 to 17 of the second. Neither game was played in one go on one build, and the latest builds were not played through again.
- **The player had help:** the heroes' HP were refilled, their attack raised in fights that had to be won, and chance encounters were off most of the
  time. So this shows that the story, places and scenes work; it says little about how hard the games are. Rewards, encounters, damage, drops and
  saving were tested apart, without help.
- Unions, fishing, hunting, settlers and all fusions were seen in play, the kitchen in a test copy; every song was compared with the original cartridge.
- Quick Save was made and loaded in the areas our saved states reach: 215 of the first game, 193 of the second.
- Mesen: spot checks only (title, loading, a battle, menus, Quick Save).

What was tested, and what was not, stands in `docs/`; all builds in `docs/BUILDS.md`. What the good ending of the first game asks for: `docs/PLAY-BOF1.md`.

| Game | Build | CRC-32 | Date | |
|---|---|---|---|---|
| Breath of Fire | 16 | 5BA2B98F | 2026-12-30 | latest build: no ENHANCED ribbon on the title any more, it is the game's own again (build 15, BEDDE0D8: two slips of the script corrected) |
| Breath of Fire II | 20 | EAC24078 | 2026-12-30 | latest build: no ENHANCED ribbon on the title any more. Please replace builds older than 19 (E8219A21): since that one **Quick Save** no longer leaves the party stuck in the Uparupa's cave (build 18 and before) or in a hunting ground (17 and before); the hero who led leads again after loading |

What you build from this source is exactly these builds (since 14 and 19; the older ones had other words in the questions of Quick Save).

## Building

You need Linux or WSL, Python 3 and [asar](https://github.com/RPGHacker/asar) 1.91, on the path or named in `ASAR`. For the tests also numpy, Pillow and
the libretro cores of snes9x and mGBA (`GBA_BIOS_DIR` = folder with your own GBA BIOS).

Put your own files here, without a copier header (CRC-32 of the SNES games: C788B696 and 67CDACC5). None of them may ever be committed
(`.gitignore` keeps them out):

| File | SHA-1 |
|---|---|
| `roms/bof1/snes/Breath of Fire (USA).sfc` | `b8a9e3023b92e0f4139428f6d7a9e0f9db70f60e` |
| `roms/bof1/gba/Breath of Fire (USA).gba` | `b30533f68037b47d5439bab0182169e4a643a38d` |
| `roms/bof2/snes/Breath of Fire II (USA).sfc` | `1f7707e606b7e9fa8fb3908bbddfcb5dea93d776` |
| `roms/bof2/gba/Breath of Fire II (USA).gba` | `d35e452d467093c4a788d290a65adf05a4270343` |
| `base/fan/bof1/BoFI_WotG_106.ips`, from the author's page (below) | `68ef9450a0cbad9f9b46b6ca016142c38b47f647` |
| `base/fan/bof2/Breath of Fire 2 Retranslation (v1.2b).ips`, from the author's page (below) | `bc516c23dab44b9eeb2c68ab2e4d784c7b4b1e8f` |

```
bash tools/build_bof1.sh     # -> build/bof1.sfc
bash tools/build_bof2.sh     # -> build/bof2.sfc
```

Each ends with `OVERLAP PASS`: no two of our files write to the same place. **Do not pass the built games on.** They hold Capcom's work and the
fans' scripts, which have terms of their own.

## Where things are

`src/bof1`, `src/bof2`: the patches, one file for each feature. `tools`: what the build needs. `tools/emu`: tests in an emulator; most start from saved
states made while playing, which are not here because they hold the games' memory. `tools/survey`: how the versions were compared. `docs`: what was found.

## Credits

- **Breath of Fire** and **Breath of Fire II** are © Capcom. This project has no connection with Capcom.
- **Breath of Fire: War of the Goddess** 1.06, script by **FlamePurge**; script expansion, tools and letter tiles by **Justin3009**; font from **Ryusui**'s
  retranslation. Its readme names more helpers. Its terms: no commercial use of any kind. https://www.romhacking.net/hacks/6611/
- **Breath of Fire II retranslation** 1.2b by **Ryusui** (script) and **d4s** (program). Its terms: to be passed on only with its readme.
  https://www.romhacking.net/translations/1384/
- **rages4calm/BreathOfFire2-Disassembly** (GPL-3.0): many addresses of the second game were found with it. It builds on **Azarem/gaia-core**
  (GPL-3.0). https://github.com/rages4calm/BreathOfFire2-Disassembly
- **asar** by its authors; **snes9x** and **mGBA** for the tests.

What this project adds was built with Claude, from Anthropic, under the maintainer's supervision.

## Licence

What this project adds is licensed under PolyForm Noncommercial 1.0.0; see [LICENSE](LICENSE). Versions up to commit
65659eb (30 December 2026) were published under the GNU General Public License, version 3, and stay so. The licence covers neither the
games nor the two fan scripts.
