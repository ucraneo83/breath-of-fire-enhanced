# Cloud handoff

Branch `cloud/endings-2026-12-29`, from `main` at `0e1fcc1`. Task: build both games, then play them by script, Breath of Fire to its
last-dragon ending, Breath of Fire II to its flying-town ending. Newest stage at the bottom. No ROM, patch or state is in this branch.

## Stage 1: Breath of Fire built and started (2026-12-29)

Input files against the README's SHA-1: the four ROMs and `BoFI_WotG_106.ips` match.
**`Breath of Fire 2 Retranslation (v1.2b).ips` is missing**, so Breath of Fire II is not built. (A patch "Keep the Great Bird" was
handed in instead; it is another hack and was not used.)

| Built | CRC-32 | SHA-1 |
|---|---|---|
| `build/bof1.sfc`, 2,097,152 bytes | `81101D9C` | `4cf8555678fc688db4cdf38ef791f77adc803c24` |

Not the README's `37B1E7F1`: that is expected (the README: the Quick Save questions are worded otherwise in this source). It was not
compared with build 13 itself, which is on the maintainer's PC only. `OVERLAP PASS`; the sum in the header is right.

Tools: asar 1.91 built from its tag; snes9x core 1.61 of Ubuntu 24.04 on arm64, so the core's path must be given in `FF4U_SNES_CORE`.

| Test | Result |
|---|---|
| `test_balance_bof1.py field` (New Game to the first room) | reached |
| `test_balance_bof1.py bosses`, `steps` | PASS, PASS |
| `test_dash_bof1.py` | PASS (3 of 3) |
| `test_notes_bof1.py` | PASS |
| option, Quick Save, drops, shop, balance `cerl` and `bugs` | not run |

The scripts of the earlier playthroughs are not in the repository. If they are on the maintainer's PC, committing them (without states) would spare
the next session from writing them again.

## Stage 2: Breath of Fire II built and started (2026-12-29)

The right patch came in later the same day: `Breath of Fire 2 Retranslation (v1.2b).ips` matches the README's SHA-1. All six input files are good now.

| Built | CRC-32 | SHA-1 |
|---|---|---|
| `build/bof2.sfc`, 4,194,304 bytes | `1D432349` | `8489952c6d3e750c4520e2f34297eae3ec217e76` |

Not the README's `1085CCFC`, for the same expected reason as in stage 1. `OVERLAP PASS`; the sum in the header is right; the retranslation's own check at
the first start ends with "Success!". New Game reaches the first room.

| Test | Result |
|---|---|
| `test_dash_bof2.py` (base with the retranslation against our build) | PASS (4 of 4) |
| `test_option.py 2`, walking with the four cases of option and B | PASS |
| `test_option.py 2`, MENU | FAIL, most likely the test's fault: it presses its buttons after 1,500 frames, while the first start's check runs to about 2,400 |
| `test_balance_bof2.py newgame` | makes its state from the original ROM, which does not fit the retranslation build; a state of our own build was used instead |
| encounters, drops, items, flying, battle window | not run |

The option screen's Dash row, by hand: Auto stores bit 7 (`81`), Normal clears it, and it comes back after "Game Start". So the MENU test needs a later start, not the build.

## Stage 3 (interim): Breath of Fire, New Game to the City of Thieves (2026-12-29)

**Neither ending is reached yet, and Breath of Fire II's playthrough has not been begun.** By the numbers of the messages, Breath of Fire stands at about a third of the story.

One recording from power-on, 1,528,678 frames (about 7 hours of play). The first 1,330,159 frames were replayed from power-on and gave the same work RAM
byte for byte (CRC `777CE071` over `$7E0000-$7EFFFF` and `$7F0000-$7FEFFF`); the rest was replayed from there and did so too (`1D658FFE`). The whole was not
replayed in one go. It fits only the build of stage 1 (`81101D9C`): any change of the code can break it.

    export FF4U_SNES_CORE=<snes9x_libretro.so>          # only if it is not where Ubuntu on x86 has it
    python3 tools/emu/replay_bof1.py tools/emu/movies/bof1.json.gz save now

Reached, in this order: Drogen, Camlon, Nanai by night and its machine, Winlan, Nina's way to Karma Tower, the lost and the won fight against the Wizard, the
twin villages, Lament Woods (Bo), Romero's soil, the floating island, the Stone Gigas (three times), the lake shrine, the wedding, the first Dragon
temple (Ryu's first form), Auria and its jail (flags `62`, `7F`).

From Auria on, as found:

1. The captain at the pier in the west of Auria (area `88`) comes first (flag `64`), then Rosewater (area `12A`, flag `65`); before that he only stammers.
2. The guards of the pass (area `C1`) then step aside. The way east: stairs to `C2`, there the **right-hand** stairs at (1696,26160), which are missing in the table
   of doors and were added to `play_bof1.py`, up to the other half of `C1`, out at its east edge.
3. Bleak is area `D4`; the King of Thieves in `F5` wants a Gold Bar for the Ice Fan.
4. The item shop in Auria (`12C`) sells the Gold Bar for 65,000. With Nina in front, the man in area `127` pays 20,000 (flag `E6`); that is all the party has now.
   20,000 more come from the mother in `128` once the faeries (area `FB`) let her son go: they ask (message 518), and the player has not managed the Yes yet.
   Another Gold Bar lies in a chest of `C1` at (1664,26720), behind a lock the party cannot open yet.

The recording ends in area `96` at (1656,22028), Bo in front, 20,000 zenny.

**Next:** the Gold Bar, the Ice Fan, through the desert to Arad; the mayor's Fife opens the Thief's Tomb (messages 677, 688), where Danq joins. Then the safe in
Auria and the Light Key. For the last dragon, the Dragon temples ask for their trials in order (messages 471 to 492): the first is done; the others want the
Dragon Blade, then the Dragon Armor, then the Dragon Helm and the form Kaiser.

**Handed over 2026-12-29:** stopped on the user's word, as the maintainer's PC is back online. Nothing goes on in the cloud. Its private working copy (ROMs, patches,
states) is not needed for anything here and was to be erased; that was not done yet when this was written. What is in this branch is all there is to take over. The maintainer's PC's own states (Breath of Fire II up to `2_b493.st`) were not opened or tried.

| File | |
|---|---|
| `tools/emu/play_bof1.py` | the player. Its first lines say how to go on from the recording |
| `tools/emu/replay_bof1.py` | plays a recording from power-on, and can keep its end as a state in `build/play` |
| `tools/emu/movies/bof1.json.gz` | the buttons, frame by frame, and the writes to work RAM. No state, no text, no data of the game |

**The player helps itself**, so this run says nothing about the balance: no chance battles (`$1091`), enemies set to 1 HP, heroes kept at 999 HP in battle,
text speed fast. All of it is written to work RAM and is in the recording. Dash is held almost everywhere.

What this run shows of the build: no fault found. The game never stopped for good; dash went through all scenes; the Wizard's hall (area `80`), which once
stopped, goes on, walking and dashing. Not looked at: the pictures as a whole (the player draws only when asked), sound, shops, Quick Save, normal battles.

What was learnt of the game, for the docs: `A7:AA00` = for each area its trapdoors (10 bytes each), its doors (11 bytes) and where one comes out at the edge; doors that are
story code stand at the end of `play_bof1.py`; `$5023` = time of day; `$5480` = the event flags; a lock opens only for the leader whose number is in the
low half of byte `$E` of its record (`8F:FD64`; 5 = Danq, 3 = rocks).

## Taken over (2026-12-29)

Merged into `main`; no source of the games was changed in the cloud, so build 13 and build 17 stay the latest. Both games had been played to an ending with
credits before this run, by other scripts and with other builds (see the README); this run repeats the first third of Breath of Fire from power-on. The
recording was not replayed here yet.
