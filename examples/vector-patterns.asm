; Different bytes within a word. Initialize the vector at addresses 512..519.
loadi r10, 512
loadi r11, 0x123456
store [r10 + 0], r11
loadi r11, 0x010203
store [r10 + 1], r11
loadi r11, 0x020304
store [r10 + 2], r11
loadi r11, 0x112233
store [r10 + 3], r11
loadi r11, 0x00AABB
store [r10 + 4], r11
loadi r11, 0x001234
store [r10 + 5], r11
loadi r11, 0x7FFFFF
store [r10 + 6], r11
loadi r11, 0x100001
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
