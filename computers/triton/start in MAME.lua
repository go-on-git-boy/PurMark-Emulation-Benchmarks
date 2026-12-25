-- Puts the benchmark game into the memory and starts it, for MAME. It is ours, licence PolyForm Noncommercial 1.0.0 like the game.
-- Start MAME in the folder with the game:  mame triton72 -autoboot_script "start in MAME.lua" -autoboot_delay 3
local cards = manager.machine.ioport.ports[":CONFIG"]
if cards:read() & 7 < 2 then        -- the game needs two memory cards of 8 KB: put them in and start the computer again, then MAME runs this script once more
  for name, field in pairs(cards.fields) do if field.mask == 7 then field.user_value = 2 end end
  local frames = 0
  benchmark_waits = emu.add_machine_frame_notifier(function() frames = frames + 1; if frames == 5 then manager.machine:soft_reset() end end)
  return
end
if benchmark_started then return end
benchmark_started = true
local file = assert(io.open("Triton Benchmark.bin", "rb"), "Triton Benchmark.bin is not in this folder")
local data = file:read("a"); file:close()
local at = {}
for i = 0 + 1, #data do at[0x2000 + i - 1 - 0] = data:byte(i) end
local cpu = manager.machine.devices[":maincpu"]
local memory = cpu.spaces["program"]
for a, v in pairs(at) do memory:write_u8(a, v) end
cpu.state["PC"].value = 0x2000
