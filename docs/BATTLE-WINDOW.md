# Breath of Fire II: the battle window

The Game Boy Advance version's faces and HP / AP bars inside the SNES window (`src/bof2/battle_window.asm`).
Layout approved by the maintainer on 2026-12-27.

## What the player sees
- Four members in two rows of two: face (since build 10 without a frame, 15 x 23 dots; whose turn it is, or who is meant: the game's highlight behind the numbers), HP over a red bar, AP over
  a green bar, ailments as the game's own icons beside the numbers. A zombie keeps its HP number and has the icon in the level's place, as in the game (since build 15; before, the icon hid the number).
- Choosing: the command menu where it was; the name and level of the one who chooses at the right.
- Acting: names and levels at the right; the enemy's window (name and bar) as on the SNES.
- Spell and item lists, enemy choice, rewards: the game's own windows, unchanged.
- United forms and children have their own faces (24 in all).

## How it works
- The game's own window code is not changed. It draws into its buffer (`$7E2000`); while its status window is in
  there, a copy of lines 19-29 is laid out anew (`$7E4800`) and sent instead of the game's lines.
- One face is 24 lines: number 8, bar 4, number 8, bar 4. The window's scroll table (`$7E3C00`, HDMA channel 7) is
  exchanged for one that shows it so, and given back when another window opens.
- Faces: BG1 below the split, with a map of its own at `$2C00` (rows 18-28), tiles `$2C80-$2DFF`. No battle
  background (69 scenes) and no effect (347 table entries) loads anything at `$2C60-$2FFF`.
- Colours: palettes 2 and 3, sent in the empty line above the window (scanline 152); the game sends all its colours
  again in every frame, so the battle picture keeps its own. Two faces share a palette: all 276 pairs are made when
  the patch is built, from the user's own GBA ROM (`tools/faces_data_bof2.py`, `build/faces_bof2.bin`: never commit).
- ROM space: faces `$ED0000-$EF27FF`, code from `$EF2800`; `$C1FEF0`, `$C6A950` (BG1SC remembered). Work RAM
  `$7E4800-$7E4BBF`.

Since build 11 the places are others (`F3:0000`-`F5:2FFF`): docs/FAN-bof2.md.

## Tests (tools/emu)
| Test | What | Result 2026-12-27 |
|---|---|---|
| `window_check_bof2.py` | every frame of a played battle: is the window whole | 0 broken of 1,500 and of 2,400 |
| `backgrounds_bof2.py` | all 69 battle scenes: the picture above the window against the original | the same dots; in 8 scenes one frame later |
| `fight_bof2.py` | battles by buttons: attacks, spell, lists, ailments, KO, victory, level up | looked at |
| `test_balance_bof2.py`, `test_encounters_bof2.py` | rewards and encounters | pass |
| timing | every HP change of a 3,000-frame battle against the original | the same frames |
| Mesen | the demo battle | looked at |

Since the retranslation is the base (build 11) the first two and the item test do not reach the demo battle any more; they say nothing now.
Their successor, in a real fight of the scripted playthrough (2026-12-29, build 14): all 69 scenes, every frame from the opening on: battle
picture seen through the window, anything below the window. Fan patch 0 faults, build 13 six scenes ($2E0, $2EE, $2F0, $2F2, $2F7, $2FB), build 14 none.

## Lessons of build 14
- Moving battle backgrounds keep a second picture below the first (rows 21 on): the picture layer must be off, or on the game's scroll value, behind
  every window that is not ours.
- The copy is laid out inside the split; in heavy fights it ends after the frame does. So: set the layers before it, skip the split's own end when
  the next frame has begun, send a finished copy before beginning another.
- Some spells stop the line tables shortly before the screen's end: nothing may depend on a value set after line 208.

Not tested: a normal playthrough, a real union (Shaman) in battle, dragon transformations, every spell.
