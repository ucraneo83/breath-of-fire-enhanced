# Breath of Fire: scripted run from New Game to Bleak

`tools/emu/play_bof1.py` plays the first game by script, `tools/emu/replay_bof1.py` plays a recording from power-on, and
`tools/emu/movies/bof1.json.gz` is the recording: the buttons, frame by frame, and the writes to work RAM. No state, no text, no data of the game.
The run covers about a third of the story. The whole game was played to an ending with other scripts (see the README).

One recording from power-on, 1,528,678 frames (about 7 hours of play). The first 1,330,159 frames were replayed from power-on and gave the same work RAM
byte for byte (CRC `777CE071` over `$7E0000-$7EFFFF` and `$7F0000-$7FEFFF`); the rest was replayed from there and did so too (`1D658FFE`). The whole was not
replayed in one go. It fits only the first game built from this source at build 13 (`81101D9C`): any change of the code can break it.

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

**The player helps itself**, so this run says nothing about the balance: no chance battles (`$1091`), enemies set to 1 HP, heroes kept at 999 HP in battle,
text speed fast. All of it is written to work RAM and is in the recording. Dash is held almost everywhere.

What this run shows of the build: no fault found. The game never stopped for good; dash went through all scenes; the Wizard's hall (area `80`), which once
stopped, goes on, walking and dashing. Not looked at: the pictures as a whole (the player draws only when asked), sound, shops, Quick Save, normal battles.

What was learnt of the game, for the docs: `A7:AA00` = for each area its trapdoors (10 bytes each), its doors (11 bytes) and where one comes out at the edge; doors that are
story code stand at the end of `play_bof1.py`; `$5023` = time of day; `$5480` = the event flags; a lock opens only for the leader whose number is in the
low half of byte `$E` of its record (`8F:FD64`; 5 = Danq, 3 = rocks).

The three stone doors on the world map (the dragon gear) open only with Danq in front, fused in his fourth form, Puka, with all three partners (`8F:FE12`):
`$100E` = 5 and the high half of `$7E5030` = 4. That half is his form: 1 Shin, 2 Debo, 3 Doof, 4 Puka. Read in the code, not yet seen in play.
