-- Puts the benchmark game into the memory and starts it, for MAME. It is ours, licence PolyForm Noncommercial 1.0.0 like the game.
-- Start MAME in the folder with the game:  mame bml3 -autoboot_script "start in MAME.lua" -autoboot_delay 3
if benchmark_started then return end
benchmark_started = true
local file = assert(io.open("Basic Master Level 3 Benchmark.mot", "rb"), "Basic Master Level 3 Benchmark.mot is not in this folder")
local data = file:read("a"); file:close()
local at = {}
for kind, line in data:gmatch("S(%d)(%x+)") do        -- Motorola S records
  if kind == "1" then
    local a = tonumber(line:sub(3, 6), 16)
    for i = 7, #line - 3, 2 do at[a] = tonumber(line:sub(i, i + 1), 16); a = a + 1 end
  end
end
local cpu = manager.machine.devices[":maincpu"]
local memory = cpu.spaces["program"]
for a, v in pairs(at) do memory:write_u8(a, v) end
cpu.state["PC"].value = 0x4440
