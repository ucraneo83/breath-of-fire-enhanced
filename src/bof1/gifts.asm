; Breath of Fire - Enhanced: names and values of the four items only the GBA version has (where they are found: drops.asm).
; Read from the user's own GBA ROM when the game is built: tools/gifts_bof1.py. They are never in our files.
assert read4($A7E2F8) == $03019040 && read4($A7E908) == $0401F444 && read4($A7EBA8) == $0400C848 && read4($A7EFD8) == $04045742, "empty items differ"
incsrc "../../build/gifts_bof1.asm"
