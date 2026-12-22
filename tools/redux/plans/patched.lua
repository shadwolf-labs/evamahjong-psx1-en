-- From a save state made with an older build: copy new code/data into RAM first (YM_LOADS = "file@hexaddr;..."),
-- then CIRCLE every YM_EVERY s (default 2) for YM_SECS s, screenshots every YM_SHOT s from YM_FROM.
local p = {}
local secs = tonumber(os.getenv("YM_SECS") or "60")
local every = tonumber(os.getenv("YM_EVERY") or "2")
local shot = tonumber(os.getenv("YM_SHOT") or "1")
local from = tonumber(os.getenv("YM_FROM") or "0")
for item in string.gmatch(os.getenv("YM_LOADS") or "", "[^;]+") do
    local f, a = string.match(item, "(.+)@(%x+)$")
    p[#p + 1] = { frame = 1, load = f, addr = tonumber(a, 16) }
end
for s = every, secs, every do p[#p + 1] = { frame = math.floor(s * 60), press = os.getenv("YM_BTN") or "CIRCLE" } end
local s = from
while s <= secs do
    local f = math.floor(s * 60) + 3
    p[#p + 1] = { frame = f, shot = string.format("f%05d", f) }
    s = s + shot
end
p[#p + 1] = { frame = secs * 60 + 5, state = "end" }
p[#p + 1] = { frame = secs * 60 + 6, quit = true }
table.sort(p, function(a, b) return a.frame < b.frame end)
return p
