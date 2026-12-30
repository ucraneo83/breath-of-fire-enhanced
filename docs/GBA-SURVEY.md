# What the GBA versions really changed (read from the ROMs)

Started 2026-12-27. Only facts read from the ROM bytes or code go in "Verified".
Scripts: `tools/survey/`. GBA addresses are ROM addresses (0x08xxxxxx) or file
offsets; SNES numbers are file offsets, as in the disassembly.

## Breath of Fire II

### Verified: the data tables are the same

| Table | SNES | GBA | Result |
|---|---|---|---|
| EXP curves, 8 characters | 0x56880 | 0x35DA10 | identical |
| Stat gains per level | 0x571B0 | 0x35E340 | identical |
| Monster formations | 0x57DF0 | 0x35EF80 | identical |
| Zone formations | 0x55668 | 0x35C7F8 | identical |
| Encounter-rate table | 0x55A60 | 0x35CBF0 | identical |
| Encounter chance table (32 bytes) | 0x19DE6 | 0x1311AC | identical |
| Monster drops | 0x54B40 | 0x35BCD0 | identical |
| Chests | 0x63D3A | 0x138DCC | identical |
| Shops | 0x3FAC0 | 0x18F738 | identical |
| Spells (cost, element, targets) | 0x584F0 | 0x196B68 | identical |
| Items (price, effect) | 0x70000 | 0x2846E8 | identical, except 7 slots that are empty on SNES (6 are real items, docs/SCRIPT-bof2.md) |
| Enemies (200 x 32) | 0x59000 | 0x193774 | 3 changes, below (and slot 127, empty on SNES, has some data) |

Enemies 184 M-Mummy, 185 Widow, 186 Ifeleet: EXP 12000 on SNES, 120 on GBA.

### Verified: no other small data edits (2026-12-27)

`tools/survey/data_edits_bof2.py`: 729 KB are byte for byte the same in both ROMs (the tables above among them; whether the events are too is not checked); inside them 477 places differ by a few bytes. What they are:

| Places | What | |
|---|---|---|
| 198 in bank `C5` | names of the monsters in the GBA's letters; three of them also the EXP above | both are in the released ROM |
| 195 in bank `C1` | pointers of tables that moved by `$52` or `$33` | no meaning |
| 69 in `E5:E4BD-F8FF`, and the inserted ones there | closing texts: places on the smaller screen, and **corrected spelling** | in since build 9, below |
| `C0:D2C0` | what an item does, item `$4F` (empty on the SNES): routine `$33`, as items 4 and 6 have. **The SNES has that routine** | in since build 9 (docs/SCRIPT-bof2.md) |
| `C4:FAF8` | y of 5 of 17 places shown one after another (`C4:F7A5`), behind the closing texts (seen in the ending) | smaller screen |
| `C1:925B`, `C1:9733-9804` | distances 48 / 64 are 36 / 48, 16 is 14 | smaller screen |
| `C8:5800`, `C8:5822` | colours | SNES colours stay |
| `C0:0880-0D00` | what the characters start with: the same numbers, other filler bytes | identical |

Spelling in the closing texts, SNES -> GBA: COOPERLATER -> COOPERATOR (5), COOPERLATE -> COOPERATE, HANTER -> HUNTER,
SORCERERESS and SOCERESS -> SORCERESS, GEDO-K-WANO -> GEDO-KA-WANO, ENGENEER -> ENGINEER, ALZHEIMER -> ALHEIMER,
MASSANGER -> MESSENGER, CHALENGER -> CHALLENGER. All seen on screen (`tools/emu/show_cast_bof2.py`); in builds 9 and 10; the retranslation has texts of its own. (CHIEF, ROTH, GATE, GATEKEEPER are in both.)

Not covered by this: program code (another processor), graphics and packed data.

### Verified: the balance change is in the code

One bit, 0x2000 of the halfword at RAM 0x02006EE8, chooses the balance.
Bit set = SNES behaviour. Bit clear = all of these:

| Change | SNES | GBA (bit clear) | GBA code |
|---|---|---|---|
| EXP of each enemy | x1 | **x2** | 0x08025AE4 |
| Zenny of each enemy | x1 | **x3** | 0x08025AEA |
| Checks after a battle with no encounter possible | 4 | **12** | 0x0800F480 |
| Encounter chance per check | x1 | **x1/2** | 0x0800F4D6 |

Not tied to the bit: the point where an encounter is forced is one group of 8
checks later on GBA (0x0800F444 against 0x32764 on SNES).

SNES places to change: enemy loader 0x0E1C2 (EXP) and 0x0E1C8 (zenny);
encounter check 0x3274A..0x327A0. No enemy overflows 16 bits after x2 / x3
(largest EXP 7000 and zenny 5656 in the GBA table).

The bit is set or cleared by a routine at 0x08091334 that reads the buttons and
switches several options. **Open:** whether a player can reach that screen.

### Verified: the script is nearly the same

Compared message by message later, short ones too: 62 of 4,096 differ (docs/SCRIPT-bof2.md). The first count:

Of 2,614 messages with 8 or more words, 2,553 (97 %) have the same wording, 59
have small changes and 2 are different (two of Watts' riddles). 99.5 % of all
4-word runs are the same. Example: "I am the King of ..." is "Prince" on GBA.
Messages under 8 words and punctuation were not compared.

### Verified: opening (screenshots, no buttons pressed, 90 s)
New title on GBA: white lettering over moving orange flames, new Capcom logo. The
demo after it is the same (the office, then Bow's battle). In that battle the GBA
shows a new menu with the character's face, and HP / AP bars with a face. Colours
are lighter than on SNES. The patched SNES ROM starts and reaches the title.

### Verified: battle faces
24 faces, not compressed: 32 x 32 dots at 0x384DB0 (0x200 bytes each), 16 x 28 at 0x3835B0 (0x100
each), a palette of its own for each at 0x387DB0 (0x20 each). Order: Ryu, Bow, Rand, Katt, Nina, Jean,
Sten, Spar, Bleu, then the united forms (names from the pictures, to be checked in the code).
tools/gba_faces_bof2.py draws them.

SNES battle screen (demo battle, one party member): the window is on BG3 (map 0x5C00), text on every
second row, the empty rows squeezed. BG2 is empty. Sprite palettes 9, 10 and 15 are free there; how many
stay free with four members and many enemies is open.

### Open
Names: done (docs/SCRIPT-bof2.md). Starting stats: identical (above). Open: menus, new pictures or scenes later in the game, saving.

### Dash (Breath of Fire II, 2026-12-27)
Both games choose the speed of a step from bits 0-2 of the walker's flags (SNES `$12DE`, GBA `0x03004711`): 0 = normal,
2 = half, 4 = double (tables SNES `C1:9DC4`, GBA `0x08131380`; code SNES `C3:28DF`, GBA `0x0800F65C`). The GBA sets 4
when the player's step begins and B is held (`0x0801225C`); an option at `0x02006EE7` turns the button round. A second
place (`0x08011D00`) does the same for another way of moving: flying over the world map (SNES: C3:23FA, step at C3:2438). In the source since 2026-12-28 (`FlyStep` in dash.asm), tested 2026-12-28 with the flying mode (`$12C1` = `$2E`) switched on in the first room: `tools/emu/test_fly_bof2.py`; still to be seen on a real flight. The option is read in no third place of the field code. Test: `tools/emu/test_dash_bof2.py`.

## Breath of Fire

### Verified
- Dash: flag 0x030043CC. Set when the player's step begins and B is held (0x0802C42C; an option at
  0x0202DBD0 + 0x2A8 turns the button round), cleared when the step ends (0x0802BF36). Doubles the step's
  speed (0x0802C0AA) and moves the walking picture on twice (0x0802D2D8). SNES: speed code 87:9F68 with a
  doubling of its own at 87:9FF4, used by a test switch of the developers (7E:FFFA). Ported 2026-12-27.
  (0x08046B28, noted here before as the dash, is the walk of another kind of figure.)
- Opening: new title on GBA (white lettering over moving blue flames), a Capcom
  logo instead of Squaresoft and the copyright pages. Ryu and the lightning is in
  both. Neither version starts a demo within 90 s.
- 111 stretches (about 385 KB) of the SNES ROM are in the GBA ROM unchanged.

### Open
- EXP, gold, encounters: done, see the balance section at the end.
- Script: decoded, compared and taken over, docs/SCRIPT-bof1.md.
- Battle portraits, added scenes, item trade (four special items, docs/SCRIPT-bof1.md).

## Claims from reviews, not checked
"Added cutscenes / CGs", "new environments" (either game), battle portraits in
the first game (BoF2 has them). Not facts.

## Breath of Fire I: balance (2026-12-27)

Read from both ROMs. SNES work RAM `$0F00-$0FBF` = GBA `0x03004F50` / `0x03004EF0` / `0x03004F30` blocks.

| What | SNES | GBA | Result |
|---|---|---|---|
| Monsters, 128 x 31 bytes | `8B:A000` | `0x082D1698` | same, only the names are coded differently |
| Rewards per level, 89 x 5 bytes | `8B:9C00` | `0x082D4674` | same |
| Payout factors | `81:F1B3` | `0x08151FA0` | same |
| EXP per level, 8 x 98 | `8B:C000` | `0x081E3ED4` | same |
| Spells | `8B:9000` | `0x082D2708` | same but for the names |
| Things, 110 x 14 bytes | `A7:F200` | `0x0822007C` | same but for the names and the first byte of Note1 and Note2 (docs/SCRIPT-bof1.md) |
| Weapons and armour, 236 x 16 bytes | `A7:E200`, `A7:E800` | `0x08220AFC`, `0x0821F67C` | same but for the names and the four special items, **ported** (docs/SCRIPT-bof1.md) |
| Encounter chances | `81:FE7D` | `0x08151318` | same |
| World map: first battle on check | 9 (`8A:DE7F`) | 13 (`0x08074F72`) | **changed**, ported |
| Dungeons: first battle, chances | `8A:DED3` | `0x0807505C` | same |
| Battle number not 0 (`$0F00`): HP - 1/4, defence - 1/4 | - (`84:81C3`) | `0x08085F10` | **new**, ported |
| Battle 61 (Cerl): a hit leaves 1 HP | - (`83:C554`) | `0x08080B5E` | **new**, ported |

- The second life of some bosses is counted from the uncut HP in both versions (`84:8D07`, `0x0807BFA8`).
- Our one difference: enemies with HP `$FFxx` (Wizard 2, Wizard 3, Mothro 69) cannot be hurt on SNES; the GBA cuts
  their HP too, which takes that away. We leave their HP whole, so these scenes stay as on SNES.
- The battle code was compared routine by routine later, see the next section.
- Tests: `tools/emu/test_balance_bof1.py` (field, bosses, cerl, steps).

## Breath of Fire I: the battle code compared (2026-12-27)

The GBA code follows the SNES code line by line, so partners are easy to find. The same, in every number: normal attack
(`84:DC32`, `0x08083C3C`), spell damage and resistances (`84:D1A8`, `0x08097230`), states and how long they last, critical
hits, cover and evasion (`84:87C8`, `0x0807C484`), poison, order of turns (`83:CEFE`, `0x08081AF0`), what enemies do and whom
they choose (`83:B837`, `0x0807F9C0`), EXP and gold (`83:CFC9`, `0x08081F84`), level-up (`83:D293`, `84:DEBF`; `0x080822AC`,
`0x08083EF0`), groups of monsters and where they appear. Every use of random numbers and every multiplication in the battle
banks has its partner with the same limits (`tools/survey/rng_bof1.py`). `83:BCA6` is never called and is missing on the GBA.

Data that differ (`data_edits_bof1.py`: small edits inside equal data; `all_tables_bof1.py`: tables the code reads):

| What | SNES | GBA | |
|---|---|---|---|
| Chance of the special action, group 14 = P.Bug (level 5): poison | `8B:9A38` 16 16 16 16 of 16 | `0x08152AFC` 1 2 4 2 | **ported** (BoF I build 7); counted in battle, 60 turns each: 60 poison on the original, 8 on the patched ROM |
| Things monsters drop, 33 pairs | `8B:BEA0`, 33 kinds of pairs | `0x08152A44`: Herb / M.Drop for all but one | **not ported**: the GBA's is plain filler |
| Steps of three people in scenes, one colour of a person | `90:8C32 8C4F ADD5 ADFF` | one step less, another value | not ported, no meaning for the game found |

New scenes: the events (bank `90`, 27 KB) are the same but for those four bytes, so the GBA adds no scenes there.

## Option screens and saving, both games (2026-12-27)

| | GBA (the same in both games) | SNES | Enhanced |
|---|---|---|---|
| Text speed | Fast / Nrml / Slow | the same | as SNES |
| Dash | Nrml / Auto | - | **added** |
| Music | on / off | BoF I: Stereo / Mono; BoF II: Stereo / Mono and Music Yes / No | as SNES |
| Buttons | - | BoF I: choose, cancel, Y, X, L, R | as SNES |
| Save files | 3, copy, erase | 3, copy, erase | as SNES |
| Quick Save | in the menu; loading it deletes it | - | **added** (BoF I build 5, BoF II build 6) |

- The setting is bit 7 of `7E:500B` (Stereo / Mono, which uses bit 0 only), so it is in the save file and 0 in
  old ones. Every reader of that byte is masked. Code: `src/bof1/options.asm`, `src/bof2/options.asm`.
- BoF II: the row is state `$0A` of the option screen (`C0:2501`), left over from a button set-up that nothing opens.
- Tests: `tools/emu/test_option.py` (choices, saving, loading, walking), `gba_menus.py`, `snes_menus.py` (pictures).

## Quick Save (2026-12-27)

GBA, both games: menu SAVE, a question (starts on No), then back to the title. There START tells of the
Quick Save, warns that starting from it deletes it and asks; No leads to the usual menu and keeps it.

Breath of Fire II, found in play on 2026-12-30: the menu also opens in hunting grounds (areas `264`-`267`, `$0C86` = 7) and at fishing places
(`$0C86` = 6). A save file cannot hold either; a Quick Save made in a hunting ground led into a void after loading. Since build 18 "Save" is grey
and refused in both (more: last section). As bird, frog or whale and in the flying town no menu opens; fused and on the sea floor (first game) Quick
Save and loading were tried and are right.

Breath of Fire II (`src/bof2/quicksave.asm`, test `tools/emu/test_quicksave.py 2`):
- A save file holds the exact map and place (`C0:3A4F`), so the Quick Save is the same block (`7E:5000-5A9F`) with a
  signature, a sum and the number of the file, at `$31:6000`.
- The three files fill 8,160 of 8,192 bytes, so the save memory is 32 KB now. `C0:164D` compares `$30:6000` with
  `$31:6000` at the start (the same memory at 8 KB) and the game never saves again when they differ; it now compares
  the first bank with itself. No other check is changed.
- Not kept, as in an ordinary save: what is not in the save file (places of people, for example).

Breath of Fire I (`src/bof1/quicksave.asm`, test `tools/emu/test_quicksave.py 1`):
- Files: `$70:0000`, `0A00`, `1400`, each `$500` bytes and a second copy `$500` further on: 7,680 of 8,192 bytes. The save
  memory is 32 KB now, the Quick Save at `$70:2000`. No check of the size was found.
- Saving uses the developers' "save anywhere" `80:FB31`; its last part (`80:FC45`) writes to the Quick Save instead of a
  file. It sets `$8000` in the saved map number: `8A:E543` then leaves the hero where he stood.
- Loading: as `80:F2A9` after "Game Start". The title asks at `80:E502` and `80:E508`.
- Back to the title: the start after switching on from `80:8030`, so that `7E:FFF9` = 1 stays (sound program loaded).
- Menu row: state 18 (`87:B237`). Number of icons `81:930D`, first cell `81:9509`, icons `81:933D`, what they open `87:D23B`.
  State 4 was not used. The icon is our own drawing, tiles `$3A0`, `$3A1`, `$3B0`, `$3B1`.

Both games keep the mark "INITOK!!" at `7E:FFF0-FFF7` (written with an index, so a search for the addresses does not
find it). The dash of BoF II used `7E:FFF5` in builds 4 to 6; it uses `7E:FFE5` since build 7.

## Breath of Fire II: the battle code compared (2026-12-28, read in both ROMs, not played)

Random numbers: SNES `C0:648B` (145 calls), chance `C0:64A6` (42); GBA `0x0802236C` (193), `0x080220F8` (29; the compiler joined some). Lists:
`tools/survey/rng_bof2.py`. SNES battle rules: `C2:42D6`-`C2:7B20`, GBA `0x08088E70`-`0x08090C40`, in the same order.

| Read side by side, the same | SNES | GBA |
|---|---|---|
| normal attack: difference of attack and defence, at least 1; for enemies a random part of the level on top; limits 8, 63, 99; 7/8, 13 as column of the spread table | `C2:4B0F` | `0x0808A078` |
| fixed and magic damage: + 0 to 7, steps by the target's value from `13D` to `C2`, at most 999 | `C2:4C61` | `0x0808A1EC` |
| hit and critical chances with their tables | `C2:45xx`-`C2:47CF` | `0x08089290`-`0x080897E0` |
| waking up and the like: 1 of 2, 1 of 64, by HP 8 / 16 / 24 and 10 / 20 / 30 (limits 2,500 and 1,250) | `C2:50AB`, `C2:524A` | `0x0808AB84`, `0x0808B210`-`0x0808B2D8` |
| instant effects: 80 - a quarter of the target's value; chance = product of two tables | `C2:5623`, `C2:5CC0` | `0x0808B6C4`, `0x0808DDD4` |
| healing and spread: +- 8 around 16 x level step; + 0 to 31 | `C2:5EFA`, `C2:5F28` | `0x0808DE10`, `0x0808DE44` |
| item Tolen (two boards of twelve fields, prizes for rows): draws until a free field comes | `C0:8FBD`, `C0:9080` | `0x0807C418`, `0x0807C540` |
| a value drawn for the party at the start: 14 / 24 / 30 of 32, x 1.1, 1.3, 1.5 or less a fifth | `C3:6C82` | `0x0801C058`, `0x0801C120` |

By their limits only (numbers and order agree, code not read line by line): what enemies choose (`C2:6170`-`C2:6EE0`, `0x0808E260`-`0x08090C40`),
what they are loaded with (`C0:DFCB`-`C0:E279`, `0x0802576C`-`0x08025FF4`), three draws of `C4:1265`-`12D3`.

Tables: the 40 or so small tables of bank `C1` that the battle code reads (`C1:8E2E`-`C1:90AF`, GBA `0x08191730`-`0x081919BF`) and the big ones (spread
`C0:C366`, damage `C0:D371` `C0:D451` `C0:D499`, chances `C0:CA6A` `C0:CA72` `C2:5EA8`, spells `C5:84F0`) are the same. `C1:8A5F`, addresses and words of
windows aside. **No difference in the battle rules found beyond the balance change above.**

The last two places, found on 2026-12-28 behind `0x080A0000` (the program goes on to about `0x080BA000`; the first lists stopped too early), are the same:
`C2:71CC` = `0x080A4000`: in the second fight with the P-Dragon (kind 4) it gets up again in one case of two, with 76, 102 or 127 / 256 of its HP;
`C2:7B20` = `0x080A65F6`: somebody who acts by himself, 10, 2 and 4 of 16.

Read later the same day, the same in both:

| What | SNES | GBA |
|---|---|---|
| level-up: experience, gains (half bytes of `C5:71B0`), random extra (column 16), spells learned, limits 999 / 511 / 255 / 9,999,999 | `C0:C7D0`-`C0:CA66` | `0x0808BD40`-`0x0808C0C0` |
| unions: which two shamans, bonuses (value x byte / 256), form, AP limit 511 | `C3:E2C8`, tables `C5:8A30`-`8D3D` | `0x0806E734`, `0x0835FBC0` |
| all 83 spells and breaths: routine and fixed strength, one by one (`tools/survey/spells_bof2.py`) | `C0:CC7A` | `0x0808D2D4` |
| dragons: 256, 512, 999 x (AP / most AP) squared, then all AP is gone | `C2:4FDC` | `0x0808A710` |

The union bonuses end at `C5:8D3D`; what follows on the GBA is the table of things hidden in the ground, on the SNES at `C5:B500`: the same.

## Breath of Fire II: scenes, people, doors (2026-12-28)

Byte for byte the same in both ROMs: list and descriptions of all scenes (`C6:CF00`-`F1C5`), doors and ways out (`C5:1800`-`48F5`), people and what
belongs to them (`C7:1000`-`CFFF`), list of figures and their records (`E6`, `E7`), things in the ground (`C5:B500`). So the GBA has **no added rooms, doors
or people**. Not proved by this: something added in program code alone (the conversations' commands are in the script, compared message by message;
events that run as code are not compared).

## Breath of Fire II: mini games, cooking, fights started by the story (2026-12-28, read in both ROMs)

**One more change of the balance found:** in the areas `97` `98` `9A` `9B` a fight (`2DD`: two Ganets, a DPaladin) can start while one walks, apart from the
usual encounters. Its chance per check is 4 of 64 on the SNES (`C4:8F04`), 3 of 64 on the GBA (`0x0803BA34`). In `src/bof2/balance.asm`; assembled 2026-12-28, **not yet
tested in play**.

| The same | SNES | GBA |
|---|---|---|
| tests of a chance: number for number but for the one above. The GBA has two such routines, and some code twice | `C0:64A6` (42) | `0x080220F8` (30), `0x080082F0` (13) |
| all fights the story starts (67 calls; `C4:E0BB` shares one), list of the arena | `C4:0417`, `C4:34E4` | `0x08029FFC`, `0x08136050` |
| fishing: chances 48 24 40 32, 30, 24 / 4, 32, 16; table by the place of the bait | `C6:6910`-`7400` | `0x08055730`-`0x08057300` |
| hunting: steps, pauses, meat, speeds (tables in another order) | `C6:7400`-`7C40`, `C1:98A4`-`9907` | `0x08057A54`-`0x08058ACC`, `0x08139BD0` |
| cooking: recipes and points, chance to fail = luck / 6, 96 points and more | `C3:E8CC`, `C3:F95E` | `0x0806F03C`, `0x0813BB80` |

Differences without a meaning for the rules: edges of the smaller screen (`C1:970E`-`9804`, `C1:9B87`-`9BCD`), last digits of a curve (`C1:9908`).
The town: next section.

Breath of Fire (I): `tools/survey/rng_bof1.py` lists the random numbers of the whole game, not only of battles (70 and 73, the GBA has some code twice).
Outside the battles the numbers agree too; `84:E62E` / `0x0804700C` was read in full.

## Breath of Fire II: the town, and all event flags (2026-12-28, read in both ROMs)

| The same | SNES | GBA |
|---|---|---|
| hiring: 1,000 zenny, flag `2F`, the counter starts at 7 | `C0:9181` | `0x0807E008` |
| three carpenters: flags `33` `35` choose the pair 2/3, 4/5, 6/7 (being built / finished) and the area 8, A, C | `C4:102F` | `0x0802E7FC` |
| time: one less for each change of area while in 8, A or C; below 0 the houses are finished | `C4:0510` | `0x0802A640` |
| residents, what they offer, cooking | people's data, `C3:F95E` | the same bytes |

The GBA has one more place that goes round the three carpenters (`0x080713C8`). It hangs on a menu nothing was seen to open; most likely the
developers'. Not taken.

**Event flags** (`tools/survey/flags_bof2.py`, `flags_follow_bof2.py`): every test, set and clear with a fixed number, whole game, about 860 places on the SNES
and 960 on the GBA (which has some code twice). Actions after conversations: SNES `C7:E500`-`EFFF`, GBA table `0x081341F0`. The same flags are set, cleared
and tested, but for the place above and one test on the GBA (`1D` in area `0E`, `0x0803956C`) that only changes how a figure is drawn. A scene or quest
that only the GBA has would need a flag or a fight of its own: **there is none**. Not covered: places that compute the number (about 60 on each side).

## Breath of Fire: where the fusions work (2026-12-28, read in the SNES ROM)

The four forms need these partners beside Danq (Karn), table `81:EFF6`: Shin Gary and Gobi, Debo Bild and Gobi, Doof Gary and Bild, Puka all three.
The second form (Debo) works on the sea floor only, the third (Doof) everywhere but there (`83:8A4E` in battle, `87:CA79` in the menu, bit 4 of
`$0DE1`); elsewhere the game says that the form cannot be fused now. Our build leaves this as it is.

## Both games: sound, spells, kitchen, held buttons (2026-12-30, builds 13 and 18)

**Songs** (`tools/emu/songs.py`, `songs_cmp.py`): the original cartridge and our build start from the same saved state, a test copy asks each for
every song by the game's own routine, and the sound chip's memory and 4.5 seconds of audio are compared. Breath of Fire: `01`, `02`, `10` and on;
sample for sample the same or a match of about .98 and more; the sound chip's memory differs only by a few bytes that change while a song plays, and in the
echo. Breath of Fire II: `10`-`40`, the whole list (`C1:8A21`): samples and song data the same, the audio starts up to 9 ms earlier or later (the
original against itself, started one picture later, also gives other samples). Numbers outside the lists load program code as if it were sound; they
are no songs. The sound effects were not played one by one. The GBA's sound was not taken over and not compared.

**Breath of Fire II, spells `01`-`37`**, each cast by Ryu in a real fight and looked at: animation, command window and bars whole, no broken line at the
bottom. Eight cannot be chosen in battle: four of the field (`1D`-`20`) and `0C` `0F` `27` `2A`; these four are grey in the bare retranslation too. The spells only
monsters have (`38` and up) were seen in fights only, not one by one.

**Kitchen:** no cook had moved into our town, so a test copy makes a cook of the smith: list, yes / no, foods taken from the bag, the dish kept until
it is fetched (Charcoal, Belladonna, Lucky Charm seen). The cook's own words and the handing over were not seen.

**Rare finds of Breath of Fire II** counted over all 65,536 states of the random number: 1 in 32, for the Soul gear 1 in 64 and 1 in 65; won in a fight,
an M-Bean and the SoulArms lie in the bag as the right kind.

**Held buttons:** up and down repeat in the item list and in shops of both games; Breath of Fire at the same pace as the bare rewrite.

**Text of Breath of Fire:** message 343 is the only one of 1,792 that differs from the bare rewrite (our correction); seen on the screen. "This is the
Scande" and "And as warrior" are the rewrite's own words.

## Quick Save in every area (2026-12-30, builds 14 and 19)

Asked for by the last audit: the places where it must be refused had been found by chance. For every area one of the saved states of the scripted
playthroughs reaches (221 of the first game, 203 of the second), "Save" was chosen in the menu, the save memory given to a fresh title and loaded; place,
leader, steps and picture were compared. In 6 and 10 of them no save is possible at that moment (scenes, battles, the end). Then the same for all 541 states of
the second game in which the party stands on a map (the block written as the game does, without the menu), and for 382 of the first.

- Breath of Fire: place, leader and steps the same everywhere. Rooms that a scene had dressed up (a wedding, a dinner, a ship leaving) come back as they
  usually are, and what an area says or does on entering comes again. In the six such places that were played on, the party could walk on as before.
- Breath of Fire II: place and steps the same everywhere but for these. **Leader:** loading put the first of the line in front; in the woods, where only one hero
  can walk, the party stood still until L or R was pressed. Now the order of walking is kept (`Party` in `src/bof2/quicksave.asm`, at `C0:470A`).
  **Area `188`**, the Uparupa's cave: after loading at the hole no step was possible; with one caught (key item `10`) entering starts a scene (let it go?)
  that leaves its trap in front of the party, and after loading it stood on the party. No "Save" there now. In the cathedral (`127`) the sermon is heard again. The clock of a
  timed room starts anew.
- An older Quick Save from a hunting ground (`264`-`267`) or from `188`: loading now takes the place from the save file of the same number; without one, or
  with one never saved since New Game (area `260`), the title does not offer it, and it stays.
- Also: an old 8 KB save file loads from a cold start in both games; after a battle, a Quick Save and a console reset the start is the same as without them
  (picture and the sound chip's memory, 26 seconds); in the first game a Herb from the first place of the bag works the same with Dash `Auto` and `Norm`.
- Not covered: areas no saved state reaches, among them some with special door records, and every moment of the story in every area.
