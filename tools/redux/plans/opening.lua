-- From power-on through the opening movie (OPEN1.STR): a shot every 30 frames (0.5 s) from 40 s to 140 s.
local p = {}
for f = 2400, 8400, 30 do p[#p + 1] = { frame = f, shot = string.format("o%05d", f) } end
p[#p + 1] = { frame = 8460, quit = true }
return p
