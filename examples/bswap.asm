; Keep the input, first swap, and second swap in separate data cells.
loadi r9, 300
loadi r1, 0x123456
store [r9 + 3], r1
bswap r4, [r9 + 3]
store [r9 + 4], r4
bswap r5, [r9 + 4]
store [r9 + 5], r5
