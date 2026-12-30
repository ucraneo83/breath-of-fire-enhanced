# Breath of Fire I & II - Enhanced

Two patches in source form for the Super Nintendo games **Breath of Fire** and **Breath of Fire II**. Pictures and sound stay those of
the SNES; balance and comfort come from the Game Boy Advance versions; the English scripts are those of two fan projects.

**This repository holds source code only.** There is no ROM in it, no ready patch, no text and no pictures of the games, and nothing of
the two fan scripts. You build the games from your own files.

## What is new

| | Breath of Fire | Breath of Fire II |
|---|---|---|
| Balance of the GBA version | bosses and story battles have a quarter less HP and defence; 12 safe checks instead of 8 after a battle on the world map; the P.Bug poisons less often | EXP x 2, zenny x 3, half the encounters, 12 safe checks instead of 4 after a battle |
| Dash | hold B, or always (option "Dash: Auto") | the same, also in the air |
| Quick Save | from the menu, in a place of its own; used once | the same |
| Shops | an arrow and the difference to what is worn, under each hero who can wear the thing | the same |
| Things only the GBA version has | S.Arms, S.Armor, S.Shld, S.Helm as rare finds; the two notes can be read | Marlin, two beans, three Soul pieces: rare finds and one shop |
| Battle window | as on the SNES | faces and HP / AP bars, made from your own GBA ROM |
| Title | ENHANCED ribbon in the logo's own colours | the same |
| Script | "War of the Goddess" by FlamePurge | retranslation by Ryusui and d4s |

In scenes everybody moves exactly as on the SNES, also with B held.

## State

Not finished. Both games have been played by script from New Game to all their endings: the first to its short and its good one (what that one
asks for: `docs/PLAY-BOF1.md`), the second to all three. Of the optional parts, the shamans' unions, fishing, hunting,
the settlers and all fusions were seen in play too, the kitchen in a test copy; every song was compared with the
original cartridge. Left: a last full audit and a play test by hand. What was tested, and what was not, stands in `docs/`. Both are tested in the snes9x core and in Mesen.

| Game | Build | CRC-32 | Date | |
|---|---|---|---|---|
| Breath of Fire | 13 | 37B1E7F1 | 2026-12-29 | latest finished build: the letters of the title ribbon are all equally thick (build 12, 5D90FD28: the two notes only the GBA version shows can be read; a word that stood twice in one message is corrected) |
| Breath of Fire II | 18 | E64396C1 | 2026-12-30 | latest finished build: **no Quick Save in a hunting ground any more** (up to build 17 the game could be saved there, but after loading there was no way out and the Quick Save was gone); "Save" is grey there and at fishing places. (Build 17, 1085CCFC: the heroes no longer vanish while the command menu is open in a battle, which happened with certain numbers of HP and AP; build 16, 1D737FDF: the letters of the title ribbon are all equally thick; build 15, EE20AE55: a hero turned into a zombie keeps the HP number in the battle window; build 14, ED50BC81: in fights with a moving background it no longer flickers through the window). **Build 12 and before had a serious fault, please replace them** (after a visit to a shop, people showed the Quick Save question instead of their words) |

What you build from this source has other checksums: the questions of Quick Save are in our own words here. Otherwise it is these builds.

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

What this project adds is under the GNU General Public License, version 3 (`LICENSE`), as is the disassembly it was made with. This covers neither the
games nor the two fan scripts.
