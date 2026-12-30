# Breath of Fire (I): the text

Since build 9 (2026-12-28) the text is that of **"Breath of Fire: War of the Goddess" 1.06 by FlamePurge**, a rewrite of the official
English script (its author asks not to call it a retranslation). `tools/fan_base_bof1.py` applies the user's own patch file to the
user's own ROM and keeps only what belongs to the text; every changed place must be in one of its two lists, or the build stops.

| Taken | Left out, and why |
|---|---|
| all messages: an address of three bytes for each of the 1,792 (`B0:8000`), texts in `B0`-`B4`; the four places that read them (`80:B4F3 B5BE BBE1`, `83:D5A8`) | its dash: ours is the GBA's, with an option |
| names of heroes (Bo Gary, Karn Danq, Ox Bild, Bleu Deis), monsters, spells (a second table for the battle at `8D:9800`), weapons, armour, things, places | elements of ten spells ("Elemental Resurgence"): a change of the balance |
| words of the menus, name entry (capitals first), opening scroll | Shin and Debo swapped in place, look and bonus. The names follow the original places: Shin is Cheyenne |
| letters (`8E:8000`, `A4:CA41`, `95:C66C`) with signs for the kinds of gear instead of "SD", "AR" ... | order of the places one can warp to; figures of the town Tunlan, colours, credits on the first screen |

Our own code moved from the banks `B0` `B1` to `B6` `B7`. The four items of the GBA have a sign in front too (`tools/gifts_bof1.py`).
The full stop is `3C` in the new letters, `2E` is "...". Below: the GBA's wording, in builds 6 to 8 (no longer built).

## The shops (seen on the screen 2026-12-28)

The original lights the faces of those who can wear the thing (`87:F8D0`; masks `81:9ACA` against byte `C` of its record) and shows what is worn
and the value before and after (`87:F4DA`: "Short 15 > 265"), but the latter only under the second icon, trading in. Since build 10 the difference
stands under each lit face while one chooses (`src/bof1/shop.asm`): hooks `87:F852` (the thing's record) and `87:F929` (the faces are drawn);
ten small digits and three signs go to tiles `$11`-`$1D` of the letters (16 colours, video memory from `$0110`), which no text uses. Compared is the
power of the two things (byte `F`), so weight, elements and special effects are not in the number. To see it: `tools/emu/show_shop_bof1.py`
makes a villager a merchant (his record in bank `90`: byte 1, bits 0-1 = 1; byte 7 = 3 weapons and armour, 1 things, 4 storage; byte 8 the list).

## The GBA's wording (builds 6 to 8, 2026-12-27)

Both games number their 1,792 messages alike (SNES: positions at `8E:F000`; texts from `8C:8000` for numbers up to `$11F`,
from `8D:8000` for the others, a position of `$8000` and more is the next bank; GBA: addresses at `0x08117DD4`). The SNES
text is not compressed in another way than with a list of 256 words (`03 xx`, list at `8C:B400`, a word ends with `03`).
Compared one by one, 147 have other words or signs, 134 only other line breaks, 9 exist on the GBA only. Tools:
`tools/survey/script_pair_bof1.py`, `script_diff_bof1.py`, `names_bof1.py`. The text itself is never in our files:
it was read from the user's GBA ROM when the game was built (that tool is no longer needed and not here).

| Messages | Taken? | What differs |
|---|---|---|
| 33 messages (list `KEY` in the tool) | yes | "key" is "Key" |
| 34 story messages (list `STORY`) | yes | two directions (94, 113: Northeast), a forest's name (264 267 306), wrong words and signs (12 32 34 45 143 145 514 822 1362 1441), other sentences (175 226 227 654 1067 1068 1119 1382), a sound earlier (377 509), small things |
| 1677 1678 1681 1683 | yes | Karn's "fusion" instead of "simulating a super form" |
| 335 373 506 757 764 866 1664 | no | a name written out: looks the same |
| 114 220 408 643 685 749 772 1380 | no | new slips of the GBA: typing, a lost end mark (643), another item (772: Goods for Gills) |
| 498 616 617 | no | need the GBA's trade of items |
| 55 texts of the item menu (list `THINGS`) | no | cut down to one short line for the GBA's window; the SNES sentences say more |
| 134 messages | no | only other line breaks |
| 976-979, 1434 1435 1438 | not needed | the trade between two consoles (the four special items "fell from the sky") |
| 1436 1437 | not yet | what Note1 and Note2 say when they are read; on the SNES they cannot be read (below) |

In 1068 we add the space the GBA forgot after a comma. Two lines too long for the SNES window are broken once more (1677 1678).
The events of the scene with 1067 and 1068 are the same bytes in both games (`90:D1F0`, `0x08226F3F`).

Names taken: Foil (weapon 93), RubyRG, LavaSH, monsters 103 Ruga, 104 Ronk, 119 Bain (counted from the Knight). Not taken:
ClmWtr (a slip for ClnWtr), Edd and EddX (Ebb), "???" for spells only monsters use, "Dummy" for HeroRG.

Room: the texts lie close together and some share their ends. Word 233 " key" is " Key" now, and word 151, which no message
used, is " key". The first part slides into the filler behind it (`8C:B3D2`); in the second, nine grown messages move, the
first into the filler in front of the table (`8E:EF02`). 

## Items the SNES game did not have (in since build 8)

| Item | Number (kind, number in its list) | On the GBA | Found from |
|---|---|---|---|
| S.Arms | 1, 15 | attack 255, weight 1 | Claw, 1 in 64 |
| S.Armor | 2, 16 | defence 90, weight 0 | Golem, 1 in 64 |
| S.Shld | 2, 58 | defence 70, weight 0 | Ruga, 1 in 64 |
| S.Helm | 2, 125 | defence 64, weight 0 | Gargoyle, 1 in 64 |

All eight heroes can wear all four. Their slots are empty on the SNES ("Dummy"); names and values are read from the GBA ROM
(`A7:E200` weapons, `A7:E800` armour, 16 bytes each; GBA `0x08220AFC`, `0x0821F67C`; the other 231 are the same). The GBA hands
them out **only while trading between two consoles** (`0x0809D4C4`). The places here were chosen with the user (2026-12-28), code
`src/bof1/drops.asm`: strong monsters met at random late in the game. All four live in the areas `1AE`-`1B1` and `1EA`-`1EC`,
the Golem also in `111`-`114` `1A1` `1A2`, the Claw also in `11E` `195`-`197`.

How the game does it: the monster that falls **last** can leave something (`84:C1B9`), chance `81:F38F` by the upper two bits
of byte 24 of its record (32, 16, 8 or 1 of 256), one of the two things of its pair (`8B:BEA0`). Ours is asked first; if it
gives nothing, everything goes on as before. `$0FB4` holds only things, so `F0`-`F3` stand for our four (`83:D50E`, `83:D530`).
As always, a full bag gets nothing. Areas and monsters: area -> zone `8B:B100`, four groups each `8B:B300`, groups `8B:B900`.
Test: `tools/emu/test_drops_bof1.py`.

**Note1 and Note2 (things 103, 104; His Note and Her Note in the rewrite) can be read, as on the GBA** (`src/bof1/notes.asm`): first byte of the record's
tail `D0`, not `F0`; what using a thing does: SNES table `87:B954`, GBA `0x08150830` (their two routines `0x0806B224` and `0x0806B29C`, messages 1436 and
1437). They go through the SNES game's own steps for "cannot be used here" (`87:BAF4`) with another text. The wording is ours.
Test: `tools/emu/test_notes_bof1.py`.

Three corrections of ours in the rewrite's text (the user's wish; `tools/fan_base_bof1.py`): message 343, a word that stood there twice is there once
(build 12); messages 1280 and 1368, an article too many before a city's name and one missing (build 15; the second one is two bytes longer and lies at
`B5:8000`). The whole script was searched for doubled words; the others have a name between them.