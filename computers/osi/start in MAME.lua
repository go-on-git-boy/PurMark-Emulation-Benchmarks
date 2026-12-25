-- Puts the benchmark game into the memory and starts it, for MAME. It is ours, licence PolyForm Noncommercial 1.0.0 like the game.
-- Start MAME in the folder with the game:  mame c1p -ramsize 20K -autoboot_script "start in MAME.lua" -autoboot_delay 3
if benchmark_started then return end
benchmark_started = true
local file = assert(io.open("Challenger 1P Benchmark.bin", "rb"), "Challenger 1P Benchmark.bin is not in this folder")
local data = file:read("a"); file:close()
local at = {}
for i = 0 + 1, #data do at[0x0300 + i - 1 - 0] = data:byte(i) end
local cpu = manager.machine.devices[":m6502"]
local memory = cpu.spaces["program"]
for a, v in pairs(at) do memory:write_u8(a, v) end
cpu.state["PC"].value = 0x0300
