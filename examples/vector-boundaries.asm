; Zero bytes, byte boundaries, and high result bits. Initialize the vector at addresses 512..519.
loadi r10, 512
loadi r11, 0x0000FF
store [r10 + 0], r11
loadi r11, 0x000100
store [r10 + 1], r11
loadi r11, 0x010000
store [r10 + 2], r11
loadi r11, 0x100000
store [r10 + 3], r11
loadi r11, 0x00FF00
store [r10 + 4], r11
loadi r11, 0x7F0000
store [r10 + 5], r11
loadi r11, 0x000080
store [r10 + 6], r11
loadi r11, 0x4080FF
store [r10 + 7], r11

; Reverse the bytes of each cell and write back to the same address.
bswap r12, [r10 + 0]
store [r10 + 0], r12
bswap r12, [r10 + 1]
store [r10 + 1], r12
bswap r12, [r10 + 2]
store [r10 + 2], r12
bswap r12, [r10 + 3]
store [r10 + 3], r12
bswap r12, [r10 + 4]
store [r10 + 4], r12
bswap r12, [r10 + 5]
store [r10 + 5], r12
bswap r12, [r10 + 6]
store [r10 + 6], r12
bswap r12, [r10 + 7]
store [r10 + 7], r12
