; Write a four-cell source vector at addresses 100..103.
loadi r0, 100
loadi r1, 23
store [r0 + 0], r1
loadi r1, 256
store [r0 + 1], r1
loadi r1, 0
store [r0 + 2], r1
loadi r1, 0x123456
store [r0 + 3], r1

; Read the source cells and write them to addresses 200..203.
loadi r2, 200
load r1, [100]
store [r2 + 0], r1
load r1, [101]
store [r2 + 1], r1
load r1, [102]
store [r2 + 2], r1
load r1, [103]
store [r2 + 3], r1
