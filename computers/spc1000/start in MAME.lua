-- Puts the benchmark game into the memory and starts it, for MAME. It is ours, licence PolyForm Noncommercial 1.0.0 like the game.
-- Start MAME in the folder with the game:  mame spc1000 -autoboot_script "start in MAME.lua" -autoboot_delay 3
if benchmark_started then return end
benchmark_started = true
local file = assert(io.open("SPC-1000 Benchmark.tap", "rb"), "SPC-1000 Benchmark.tap is not in this folder")
local data = file:read("a"); file:close()
local at = {}
local function byte(p) return tonumber(data:sub(p + 2, p + 9), 2) end        -- a 1 comes before each byte
local _, head = data:find(("1"):rep(40) .. ("0"):rep(40) .. "1", 1, true)
local _, body = data:find(("1"):rep(20) .. ("0"):rep(20) .. "1", head + 1000, true)
local n = byte(head + 18 * 9) + byte(head + 19 * 9) * 256
for i = 0, n - 1 do at[0x8000 + i] = byte(body + i * 9) end
local cpu = manager.machine.devices[":maincpu"]
local memory = cpu.spaces["program"]
for a, v in pairs(at) do memory:write_u8(a, v) end
cpu.state["PC"].value = 0x8000
