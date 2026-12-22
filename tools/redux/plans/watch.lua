-- Free-RAM check: write breakpoint over YM_WA..YM_WB (default the spare heap 800BDB28..800BFF00), CIRCLE every
-- YM_EVERY seconds (default 2) for YM_SECS seconds, screenshot every 10 s, RAM dump every 30 s, state at the end.
local wa = tonumber(os.getenv("YM_WA") or "0x800BDB28")
local wb = tonumber(os.getenv("YM_WB") or "0x800BFF00")
local secs = tonumber(os.getenv("YM_SECS") or "120")
local every = tonumber(os.getenv("YM_EVERY") or "2")
local btn = os.getenv("YM_BTN") or "CIRCLE"
local p = { { frame = 2, bp = wa, kind = "Write", width = wb - wa, max = 50 } }
for s = every, secs, every do p[#p + 1] = { frame = math.floor(s * 60), press = btn } end
for s = 10, secs, 10 do p[#p + 1] = { frame = s * 60 + 30, shot = string.format("w%04d", s) } end
for s = 30, secs, 30 do p[#p + 1] = { frame = s * 60 + 31, dump = string.format("w%04d", s) } end
p[#p + 1] = { frame = secs * 60 + 40, state = "end" }
p[#p + 1] = { frame = secs * 60 + 41, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
