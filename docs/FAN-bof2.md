# Breath of Fire II: moving to the retranslation (work in progress, 2026-12-28)

Base: the user's clean ROM + the user's own patch "Breath of Fire 2 Retranslation (v1.2b).ips" (Ryusui, d4s), 4 MB, HiROM.
`tools/apply_ips.py` applies it; the result for study is `build/fan_bof2.sfc` (CRC 1320298E). None of its text goes into our files.

What it brings: a program of its own before the game (reset vector `C0:EB98`), its own text display, options with a see-through text
box, running with B, shops that sell up to nine pieces, HP and AP shown in the battle menus.

- On the first start it adds up the whole ROM and compares with the sum in the header (`C8:CE55`-`CEBD`, `C0:FFDC`). asar writes a
  right sum, so our build should pass; **to be seen on the screen**.
- It has a warning that saves of other versions do not fit (text at `F8:6920`). **To find out: what it looks at**, and whether saves of our
  builds 1-10 can be kept.
- Free: `F3:0000`-`F7:FFFF` and more (`F2:F300` + 0x50D00). Bank C0 is nearly full: only small places.

**State 2026-12-28:** everything is moved and assembles on the new base without overlaps (`tools/build_bof2.sh`, base made by
`tools/fan_base_bof2.py`).

| Part | Now |
|---|---|
| balance, dash, drops, Quick Save, battle window, faces | `F3:0000`-`F5:FFFF`; hooks as before |
| what must be in bank C0 | where the old window texts were, `C0:98D4`-`9CAF` (texts are read from bank C5 only, `C0:976A`); the old button row `C0:2699` |
| options | a row of its own, "Dash", above Done: state `$0E` of the retranslation's list `C0:FE2C` |
| Quick Save | line "Save" in its menu text; the two windows of the menu made two lines taller / smaller, `C1:85A4` |
| the six items | in both lists of records: `C7:0000` (old) and `F8:1910` + 32 n (old record + name of 16 letters) |
| shop 43 with the Marlin | in the place of shop 11's list, which was the same as shop 8's |
| GBA wording, closing texts | dropped |

Seen in the emulator (build 11, 2026-12-28): the check at the first start passes; option row; menu, Save, loading; dash (its own B run at
`C3:1385` gives way to ours); battle with one and four heroes; EXP x 2, zenny x 3; encounters; a rare find; shop with the Marlin; the six items.
What the battle window needed: the split ends with the text layer alone (`C0:FDA7`), a table moves the picture layer behind the window
(`C6:AC63`), the blue is added to that layer too (`C6:AAF1`), names start in column 1, digits are `A0`-`A9` (`30`-`39` are overwritten by names).

Saves: its files begin with another mark than the original's (`C1:8125`), so older ones count as empty; they stay in the save memory until a new
game is saved over them. Left like that: its author says they do not fit.

What was open here (ribbon, drop chances, spells, united heroes, battle scenes, a longer playthrough) is done: builds 12 to 18 and the last section of
`GBA-SURVEY.md`.

## Build 12 (2026-12-28)

- **Ribbon (taken off again in build 20; its source is in the history up to 85cd7f4):** 22 sprites over the retranslation's title (`src/bof2/ribbon.asm`, `tools/ribbon_sprites.py`); that program uses no sprites itself. Step `$1A` loads
  (`C0:FA43`), steps `$1B`-`$1D` show it (`C0:EE4F`); it rises with the logo (`$34`). Tiles at `$2E00`, colours: the original logo's.
- **Shop:** `C3:A004` goes through the four members: what is worn = `$7E5016` + place (`C3:F8DF`), who can wear it = byte `D` of the record, dark face = `$30`
  in `$0007`; power = byte `E`. `src/bof2/shop.asm` writes the difference over the lit face (`C3:A079`) and takes it away before "Buy / Sell" (`C3:D6EE`). The text's
  layer is put in front of the sprites there (`$C6` bit 3). Signs in the places of umlauts of the font (`D7:6FA0`). To see it: `tools/emu/show_shop_bof2.py`.
