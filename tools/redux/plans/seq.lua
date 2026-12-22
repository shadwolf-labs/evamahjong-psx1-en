-- From a save state: a button sequence given in YM_SEQ ("BUTTON@seconds,...", e.g. "CIRCLE@1,DOWN@3"),
-- screenshots every YM_EVERY seconds (default 1) until YM_SECS (default 20), RAM dump + state "end" at the end.
local p = {}
local secs = tonumber(os.getenv("YM_SECS") or "20")
local every = tonumber(os.getenv("YM_EVERY") or "1")
for item in string.gmatch(os.getenv("YM_SEQ") or "", "[^,]+") do
    local b, s = string.match(item, "(%w+)@([%d.]+)")
    p[#p + 1] = { frame = math.floor(tonumber(s) * 60), press = b, hold = tonumber(os.getenv("YM_HOLD") or "6") }
end
for s = every, secs, every do p[#p + 1] = { frame = math.floor(s * 60) + 1, shot = string.format("s%04d", math.floor(s * 10)) } end
p[#p + 1] = { frame = secs * 60 + 5, dump = "end", state = "end" }
p[#p + 1] = { frame = secs * 60 + 6, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
