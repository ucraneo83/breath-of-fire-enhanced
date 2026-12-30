# All builds

Every build that was released (to the maintainer; the games themselves are not published). Breath of Fire to build 13 and Breath of Fire II to build 18
were made with other words in the questions of Quick Save than this repository has, so they cannot be rebuilt bit for bit from a commit here. **From
builds 14 and 19 on, the released file is exactly what the commit gives** that names it in its message.

Fixed file names: `Breath of Fire - Enhanced.sfc`, `Breath of Fire II - Enhanced.sfc`.

## Breath of Fire (2,097,152 bytes)

| Build | CRC-32 | Date | Changes |
|---|---|---|---|
| 1 | AF266E73 | 2026-12-27 | ENHANCED ribbon under the title logo, in the logo's own colours; ROM enlarged to 2 MB |
| 2 | 8FDAAE59 | 2026-12-27 | GBA balance: enemies in boss and story battles have a quarter less HP and defence, 12 instead of 8 safe checks after a battle on the world map, a hit cannot kill Cerl in her story battle |
| 3 | 7B6D5E55 | 2026-12-27 | Dash: hold B to walk twice as fast, as on the GBA (src/bof1/dash.asm) |
| 4 | 5886209A | 2026-12-27 | Option "Dash: Norm / Auto" in the option screen, as on the GBA (Auto: always dash, B walks) |
| 5 | DB128417 | 2026-12-27 | Quick Save: a ninth icon SAVE in the menu; save memory 32 KB instead of 8 (the files stay in their place) |
| 6 | FC58ACFE | 2026-12-27 | The wording of the GBA script: 71 messages and 6 names (docs/SCRIPT-bof1.md) |
| 7 | 68FC4945 | 2026-12-27 | The P.Bug poisons as on the GBA, in 1 to 4 of 16 turns; it was every turn (docs/GBA-SURVEY.md) |
| 8 | 82FC5602 | 2026-12-28 | The four items only the GBA has: S.Arms, S.Armor, S.Shld, S.Helm, rare finds (1 in 64) from Claw, Golem, Ruga and Gargoyle (docs/SCRIPT-bof1.md) |
| 9 | 0BF2078E | 2026-12-28 | The script, names, letters and signs for the kinds of gear of "War of the Goddess" 1.06 by FlamePurge, instead of the GBA's wording (docs/SCRIPT-bof1.md) |
| 10 | 9F52C78C | 2026-12-28 | Shops for weapons and armour: while choosing, an arrow and the difference to what is worn under each hero who can wear the thing (src/bof1/shop.asm) |
| 11 | 735E2505 | 2026-12-28 | Dash with companions: they keep up now. In builds 3 to 10 they fell behind, and a scene could then wait for ever (Karma Tower, the Wizard's hall). In scenes everybody moves exactly as on the SNES, also with B held or Dash on Auto (src/bof1/dash.asm) |
| 12 | 5D90FD28 | 2026-12-29 | The two notes only the GBA shows can be read (src/bof1/notes.asm); a word that stood twice in one message of the script is there once. Played by script to the ending; checked in Snes9x and Mesen |
| 13 | 37B1E7F1 | 2026-12-29 | The letters of the ENHANCED ribbon are all equally thick now; N and A looked thin beside E and H (src/ribbon_letters.txt). Nothing else changed. Title checked in Snes9x and Mesen |
| 14 | D3F1C3FF | 2026-12-30 | The shop's comparison keeps its numbers in memory nothing else uses (before, at the end of a buffer the game fills with tiles; no fault was seen). New words in the questions of Quick Save. Tested by saving and loading in the areas our saved states reach; old 8 KB save files; Snes9x and Mesen |
| 15 | BEDDE0D8 | 2026-12-30 | Two slips of the script corrected (the user's wish): the guard at the Imperial Capital says its name without an article, and Seyra says "as a warrior". Nothing else changed. Both looked at on the screen; Quick Save, options, Snes9x and Mesen |
| 16 | 5BA2B98F | 2026-12-30 | The ENHANCED ribbon is gone from the title (the maintainer's wish): the title is the game's own again, picture for picture, with PRESS START back in its old place. Nothing else changed. Quick Save, options, Snes9x and Mesen |

## Breath of Fire II (4,194,304 bytes)

| Build | CRC-32 | Date | Changes |
|---|---|---|---|
| 1 | A73C815B | 2026-12-27 | GBA balance: EXP x2, zenny x3, encounter chance halved, 12 safe steps after a battle; M-Mummy, Widow, Ifeleet give 120 EXP before the x2 |
| 2 | 15A38C9B | 2026-12-27 | ENHANCED ribbon under the title logo, in the logo's own colours; PRESS START lower |
| 3 | 3F741C31 | 2026-12-27 | Battle window with the GBA faces and HP / AP bars (docs/BATTLE-WINDOW.md) |
| 4 | BFE9C5E8 | 2026-12-27 | Dash: hold B to walk twice as fast, as on the GBA (src/bof2/dash.asm) |
| 5 | 3AFCCA24 | 2026-12-27 | Option "Dash: Nrml / Auto" in the option screen, as on the GBA (Auto: always dash, B walks) |
| 6 | 571BB88A | 2026-12-27 | Quick Save in the menu, as on the GBA; save memory 32 KB instead of 8 (old saves stay valid) |
| 7 | FCC4FF74 | 2026-12-27 | The dash (builds 4 to 6) wrote into a mark the game keeps for its restart; it has a place of its own now |
| 8 | 8567F808 | 2026-12-27 | The wording of the GBA script: 23 messages and 5 names (docs/SCRIPT-bof2.md) |
| 9 | 371AF6C7 | 2026-12-27 | The six items only the GBA has: Marlin (fish shop of TownShip, 2,000 coins), E-Bean, M-Bean, SoulArms, SoulSprd, SoulRobe (rare finds, docs/SCRIPT-bof2.md); corrected spelling in the closing texts |
| 10 | 1E8EFFBF | 2026-12-28 | Battle window: whole faces without a frame and with more of their own colours; whose turn it is shows as the game's highlight behind the numbers (docs/BATTLE-WINDOW.md) |
| 11 | FFD6A870 | 2026-12-28 | On the retranslation 1.2b by Ryusui and d4s (docs/FAN-bof2.md): its text, letters, pictures and opening, with everything of build 10. **Saves of builds 1 to 10 are not recognised.** The ENHANCED ribbon is missing for now: the title is another one |
| 12 | B3CBA36D | 2026-12-28 | The ENHANCED ribbon on the retranslation's title; shops for weapons and armour: an arrow and the difference to what is worn on each hero who can wear the thing (src/bof2/shop.asm) |
| 13 | 13E74BF9 | 2026-12-29 | **After a visit to a shop people no longer show the Quick Save question instead of their words** (build 12 and before); no strip of odd dots under the battle window (Harpies on Mt. Fubi); the third hero's face no longer covers the Quick Save question; dash also while flying; a rare fight comes in 3 of 64 cases, as on the GBA. Checked in Snes9x and Mesen |
| 14 | ED50BC81 | 2026-12-29 | Battle window: in fights with a moving background (Munmar in the whale, 6 of the 69 battle scenes) the background no longer flickers through the window, and no bars repeat below it; in an exact emulator (Mesen) the window's first line is whole. All 69 scenes checked in a fight; Snes9x and Mesen |
| 15 | EE20AE55 | 2026-12-29 | Battle window: a hero turned into a zombie keeps the HP number (before, the icon hid it); the icon stands in the level's place, as in the original. Checked: all 69 battle scenes, items, dash, flight; Snes9x and Mesen |
| 16 | 1D737FDF | 2026-12-29 | The letters of the ENHANCED ribbon are all equally thick now (src/ribbon_letters.txt). Nothing else changed. Title checked in Snes9x and Mesen |
| 17 | 1085CCFC | 2026-12-29 | Battle window: the heroes no longer vanish while the command menu is open (up to build 16, with certain numbers of HP and AP: 26 of 1,616 tried, now none of 1,429). Played by script from New Game through the ending and the credits. Checked: all 69 battle scenes, items, dash, flight; Snes9x and Mesen |
| 18 | E64396C1 | 2026-12-30 | No Quick Save in a hunting ground any more (up to build 17: after loading there was no way out and the Quick Save was gone); "Save" is grey there and at fishing places. Checked: scenes, items, dash, flight; Snes9x and Mesen |
| 19 | E8219A21 | 2026-12-30 | Quick Save: the hero who led leads again after loading (before, always the first of the line; in the woods the party then could not walk until the leader was changed). "Save" is grey in the cave of the Uparupa as well: after loading there the party could stand still for good. A Quick Save made in a hunting ground or in that cave by an older build now brings the party back to the place of the save file. New words in the questions. Tested by saving and loading in the areas our saved states reach; 69 battle scenes as in build 13; old 8 KB save files; Snes9x and Mesen |
| 20 | EAC24078 | 2026-12-30 | The ENHANCED ribbon is gone from the title (the maintainer's wish): the title is the game's own again, picture for picture as in the retranslation. Nothing else changed. Quick Save, options, Snes9x and Mesen |
