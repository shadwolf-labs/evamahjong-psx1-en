-- From a save state: exec breakpoint at YM_BP (logs registers + YM_A0 bytes at a0, up to YM_MAX hits), CIRCLE every
-- YM_EVERY s (default 3) for YM_SECS s (default 30), screenshot every 5 s.
local secs = tonumber(os.getenv("YM_SECS") or "30")
local every = tonumber(os.getenv("YM_EVERY") or "3")
local p = { { frame = 2, bp = tonumber(os.getenv("YM_BP")), max = tonumber(os.getenv("YM_MAX") or "40"),
              a0bytes = tonumber(os.getenv("YM_A0") or "0") > 0 and tonumber(os.getenv("YM_A0")) or nil } }
for s = every, secs, every do p[#p + 1] = { frame = math.floor(s * 60), press = "CIRCLE" } end
for s = 5, secs, 5 do p[#p + 1] = { frame = s * 60 + 30, shot = string.format("b%04d", s) } end
p[#p + 1] = { frame = secs * 60 + 40, state = "end" }
p[#p + 1] = { frame = secs * 60 + 41, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
