-- Power-on (or YM_LOAD state): button sequence YM_SEQ ("BTN@s,..."), screenshots every YM_EVERY s (fractions ok)
-- from YM_FROM to YM_SECS, named by frame number (fNNNNN).
local p = {}
local secs = tonumber(os.getenv("YM_SECS") or "20")
local every = tonumber(os.getenv("YM_EVERY") or "1")
local from = tonumber(os.getenv("YM_FROM") or "0")
for item in string.gmatch(os.getenv("YM_SEQ") or "", "[^,]+") do
    local b, s = string.match(item, "(%w+)@([%d.]+)")
    p[#p + 1] = { frame = math.floor(tonumber(s) * 60), press = b, hold = tonumber(os.getenv("YM_HOLD") or "6") }
end
local s = from
while s <= secs do
    local f = math.floor(s * 60) + 1
    p[#p + 1] = { frame = f, shot = string.format("f%05d", f) }
    s = s + every
end
p[#p + 1] = { frame = secs * 60 + 5, state = "end" }
p[#p + 1] = { frame = secs * 60 + 6, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
