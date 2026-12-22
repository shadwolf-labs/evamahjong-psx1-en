-- Opening movie (OPEN1.STR) from power-on: callers of LoadImage (0x80027764) while it plays, shots, RAM dumps.
local p = { { frame = 2900, bp = 0x80027764, max = 3000, uniq = "ra" } }
for i = 0, 12 do p[#p + 1] = { frame = 2400 + i * 150, shot = string.format("o%02d", i) } end
p[#p + 1] = { frame = 3300, dump = "m1" }
p[#p + 1] = { frame = 3302, dump = "m2" }
p[#p + 1] = { frame = 4300, quit = true }
return p
