# Breath of Fire: scripted run from New Game to Bleak

`tools/emu/play_bof1.py` plays the first game by script, `tools/emu/replay_bof1.py` plays a recording from power-on, and
`tools/emu/movies/bof1.json.gz` is the recording: the buttons, frame by frame, and the writes to work RAM. No state, no text, no data of the game.
The run covers about a third of the story. The whole game was played to an ending with other scripts (see the README); what they found out about
the good ending stands at the end of this page.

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
Auria and the Light Key. For the last dragon, see the end of this page.

**The player helps itself**, so this run says nothing about the balance: no chance battles (`$1091`), enemies set to 1 HP, heroes kept at 999 HP in battle,
text speed fast. All of it is written to work RAM and is in the recording. Dash is held almost everywhere.

What this run shows of the build: no fault found. The game never stopped for good; dash went through all scenes; the Wizard's hall (area `80`), which once
stopped, goes on, walking and dashing. Not looked at: the pictures as a whole (the player draws only when asked), sound, shops, Quick Save, normal battles.

What was learnt of the game, for the docs: `A7:AA00` = for each area its trapdoors (10 bytes each), its doors (11 bytes) and where one comes out at the edge; doors that are
story code stand at the end of `play_bof1.py`; `$5023` = time of day; `$5480` = the event flags; a lock opens only for the leader whose number is in the
low half of byte `$E` of its record (`8F:FD64`; 5 = Danq, 3 = rocks).

## The good ending: what it asks for

Read in the code and then played by script in build 13 (`37B1E7F1`) on 2026-12-29, up to the END picture. The script
refills the heroes' HP and raises their attack in fights it has to win, so this says nothing about how hard the trials and the last fight are.

1. **Danq's four fusions**, each taught by a Shaman, Danq in front and not fused: Cheyenne (form 1) in Guntz behind the wardrobe of the Chief's house, area `8`;
   Debo (2) in Gust, area `B`; Lancru (3) in area `8F`, where Mogu digs at (181,103) on the world map; Pukagyul (4) in Bleak, area `A`: in the house `F4`
   Danq as Lancru pushes the lid beside the upper left bed (`87:8374` asks for form 3). `$7E5030`, high half = the form.
2. **The three stone doors** (248,181), (93,121) and (89,209) open for Danq as Pukagyul (`8F:FE12`: `$100E` = 5 and `$7E5030` = `$40`): face the slab, press A, walk in.
   They hold the armour pieces Night, Love and Wind, **not** the dragon gear, and are not needed for the ending.
3. **The dragon gear is fished** with the Great Rod (Rod5) and any bait, one square before the spot (`87:A4C2`): the Sword at the well (137,87), the Shield at (95,111), the Helm at
   (249,281), the Armor in Spring (area `180`) from the pier at (189,3263), to which Gobi swims, once the town has thawed. The bag needs a free place:
   with 63 things in it the fish got away every time (eight tries), with room it was caught at once. The well at (225,109) gives a Moss Slab.
4. **The temples** look only into the bag (scripts from `90:C842`), Ryu in front: the second (146,235) wants the Sword, the third (116,85) the Armor.
5. **Infinity**: with the third trial won and the Helm in the bag, Ease Cave (164,99), last room (area `9A`): Gobi in front dives from the steps at (200,1322); below, area `11B`,
   Ryu in front. In battle Infinity costs 60 AP and joins all four heroes.
6. **Myria**, area `1B2`: answer No and fight; Infinity (60 AP needed) blasts the girl and shows her true form, which the four fight next. Its bar is empty long before the end:
   31,000 HP (`$15CC`) stand behind it. Without Infinity the girl only offers her pact again.

Mogu's digging places on the world map (`8A:FD32`): (72,162), (181,103), (277,75), (73,189), (91,377), (201,69).
