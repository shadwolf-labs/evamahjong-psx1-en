-- Boot, skip the opening movie with START, reach the title screen, save a state there and explore the first menu.
local p = {}
local function at(s, t) t.frame = math.floor(s * 60); p[#p + 1] = t end
at(48, { press = "START" })
for s = 50, 60, 2 do at(s, { shot = string.format("t%03d", s) }) end
at(60.5, { state = "title" })
at(61, { press = "START" })
for s = 62, 70, 2 do at(s, { shot = string.format("t%03d", s) }) end
at(70.5, { state = "menu" })
at(71, { press = "CROSS" })
for s = 72, 84, 2 do at(s, { shot = string.format("t%03d", s) }) end
at(84.5, { dump = "m084", state = "menu2" })
at(85, { quit = true })
return p
