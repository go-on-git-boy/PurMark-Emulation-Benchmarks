-- Puts the benchmark game into the memory and starts it, for MAME. It is ours, licence PolyForm Noncommercial 1.0.0 like the game.
-- Start MAME in the folder with the game:  mame newbrain -exp "" -snapview native -autoboot_script "start in MAME.lua" -autoboot_delay 7
if benchmark_started then return end
benchmark_started = true
local file = assert(io.open("NewBrain Benchmark.bin", "rb"), "NewBrain Benchmark.bin is not in this folder")
local data = file:read("a"); file:close()
local at = {}
for i = 0 + 1, #data do at[0x0F00 + i - 1 - 0] = data:byte(i) end
local cpu = manager.machine.devices[":409"]
local memory = cpu.spaces["program"]
for a, v in pairs(at) do memory:write_u8(a, v) end
cpu.state["PC"].value = 0x0F00
