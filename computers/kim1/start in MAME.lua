-- Puts the benchmark game into the memory and starts it, for MAME. It is ours, licence PolyForm Noncommercial 1.0.0 like the game.
-- Start MAME in the folder with the game:  mame kim1 -sl1 mtuk1008 -sl2 mtuk1016 -autoboot_script "start in MAME.lua" -autoboot_delay 3
if benchmark_started then return end
benchmark_started = true
local file = assert(io.open("KIM-1 Benchmark.kim", "rb"), "KIM-1 Benchmark.kim is not in this folder")
local data = file:read("a"); file:close()
local at = {}
for i = 9 + 1, #data do at[0x2000 + i - 1 - 9] = data:byte(i) end
local cpu = manager.machine.devices[":maincpu"]
local memory = cpu.spaces["program"]
for a, v in pairs(at) do memory:write_u8(a, v) end
cpu.state["PC"].value = 0x2000
