# Breath of Fire II: the GBA wording in the SNES game (2026-12-27)

Both games number their 4,096 messages alike (SNES: positions at `E2:E000`, banks `E9`-`EC`; GBA: addresses at
`0x081894B4`). Decoded and compared one by one: 4,034 are the same in every word, sign and line break, 62 differ.
Tools: `tools/survey/script_pair_bof2.py`, `script_diff_bof2.py`, `names_bof2.py`. The text itself is never in our files:
in builds 8 to 10 it was read from the user's GBA ROM when the game was built. Since build 11 the retranslation's text is used.

| Messages | Taken? | What differs |
|---|---|---|
| 89 452 537 1007 | yes | SNES has no end mark: the next message, of somebody else, follows. The GBA ends them |
| 588 3131 | yes | SNES shows a wrong code instead of the speaker's name (Nina, Gayne) |
| 670 | yes | the frog is a Prince, not a King |
| 3083 | yes | the client of the diet is the Queen, not the Princess |
| 3779 3815 | yes | wrong names (Aunt Daisy, Habaruku) |
| 660 2062 3924 | yes | spelling of a French phrase |
| 1058 | yes | the speaker's mood goes up instead of down (command `11`) |
| 1374 | yes | buttons by letter (A, B) instead of colour; right on the SNES pad too |
| 2704 | yes | description of a weapon: for a fighter |
| 3435 3437 | yes | two new riddles of Watts. The right answers are in the same place (5th, 4th), checked in both codes |
| 3427 3436 3438 3439 | yes | capitals and full stops in riddles |
| 0 | yes | a date left by the developers, now dots |
| 39 154 272 311 1683 | no | same words, other line breaks |
| 2613 2627-2643 2688-2694 2790 | no | same words; SNES shows "All" and "Single" in colour |
| 3594 | no | a sign drawn in another way |
| 2336-2340 | build 9 | descriptions of items the SNES game does not have; 510 messages after them were packed anew to make room |
| 2432 2433 | not yet | messages of the GBA's trade of items between two consoles |

Names taken: DluxRod, Porgy (item and fishing screen), Mckrl (fishing screen), HighFort, Habaruku (monster 190).

Notes for the packing: a word of the dictionary (`03 xx`) is a length and that many letters. After a new line (`02`) or page
(`04`) the game looks at the next byte: a quotation mark `3A` standing there itself hangs out to the left, one inside a
dictionary word does not. Messages moved along keep the form they had. Three of the four banks are full: longer messages
make room by packing the ones after them tighter.

## Items the SNES game did not have (in since build 9)

| Item | GBA name | Description |
|---|---|---|
| 79 | Marlin | HP and bad status of all, as the MoonDrop, in the menu and in battle |
| 89, 90 | E-Bean, M-Bean | the most HP + 30 (to 999), the most AP + 30 (to 511), for good |
| 176, 177, 178 | SoulArms, SoulSprd, SoulRobe | offence 255 for men, 200 for women; defence 255 for all. The best others: 160 and 80 |

None is in the table of shops or of monsters' drops. The GBA hands them out **only as a bonus for trading items between two
consoles** (steps of the trade: `0x0818F658`; the bonus is chosen at `0x08082E8C` from the table `0x0818F704`, five grades of
five items: grade 2 Marlin, 3 SoulArms, 4 SoulArms, SoulRobe, SoulSprd, E-Bean, M-Bean). The messages 2432 and 2433 belong
to that trade. The SNES has no such trade; their places here were chosen with the user (2026-12-27), code `src/bof2/drops.asm`:

| Item | Where | |
|---|---|---|
| Marlin | the fish shop of a resident of TownShip (shop 43) | 2,000 coins. The GBA's record says 200, but no shop there sells it, and a Tuna costs 300 |
| M-Bean | Magicmas, Carm | 1 in 32 |
| E-Bean | DPaladin, Headhutr | 1 in 32 |
| SoulArms, SoulRobe | E-Dragon | 1 in 64 each |
| SoulSprd, SoulRobe | Kimaira | 1 in 64 each |

These are the monsters with the most EXP one meets at random. What they carried before is unchanged: the game chooses first
(`C0:E212`: chance `C0:92A5`, 39 to 255 of 256; one in four gives the second thing of the pair), then ours may take its place.
Weapons are `5C` to `B1` on the GBA, `5C` to `B2` on the SNES (`C3:B83F`, `C2:0B3A`): moved, or the SoulRobe would be a weapon.
Shops: `C3:FA60`, 48 places; numbers below `60` are prices of inns. Records of people (`C7`): `+7` 2 = things, 3 = weapons and
armour, 1 and 5 = inns; `+8` the number. Test: `tools/emu/test_drops_bof2.py`.

What an item does: menu `C0:6D17` (GBA `0x0813E7EC`), battle `C0:CA7A` (GBA `0x0808CA4C`; over all 253 items only the Marlin
differs), what is seen in battle `C0:D271` (GBA `0x08193170`). Code: `src/bof2/items.asm`; test `tools/emu/test_items_bof2.py`.
