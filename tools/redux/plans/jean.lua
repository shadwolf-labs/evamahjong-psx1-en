-- From power-on to the first lines of Jean's story route (Story Mode, default first character), then CIRCLE
-- every 4 s; screenshots every YM_EVERY s (default 2) from 96 s to YM_SECS (default 140).
local secs = tonumber(os.getenv("YM_SECS") or "140")
local every = tonumber(os.getenv("YM_EVERY") or "2")
local p = {}
local function at(s, t) t.frame = math.floor(s * 60); p[#p + 1] = t end
at(48, { press = "START" }); at(61, { press = "START" }); at(72, { press = "CIRCLE" })
at(75, { press = "LEFT" }); at(76, { press = "CIRCLE" })
for s = 82, secs - 2, 4 do at(s, { press = "CIRCLE" }) end
for s = 96, secs, every do at(s + 0.5, { shot = string.format("j%04d", math.floor(s * 10)) }) end
at(101.7, { state = "jean0" })
at(secs + 1, { dump = "end", state = "end" })
at(secs + 1.1, { quit = true })
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
