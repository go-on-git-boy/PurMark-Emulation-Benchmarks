-- Laserdisc Benchmark for DirkSimple, own work. It plays by itself: the disc jumps from clip to clip like in a laserdisc game, a player answers every sign, and at the end it shows a page that stays.
DirkSimple.gametitle = "Laserdisc Benchmark"
local VERSION, EXPECT = 1, 0xE5F58AA8
local NAME = { "FLIGHT", "RACE", "CROWD", "BATTLE" }
-- the disc, in thousandths of a second: 5 seconds of dark picture, then the four films of 10 seconds with half a second between them, then dark again
local TITLE, FIRST, NEXT, PAGE = 0, 5000, 10500, 2000
local CLIP, CLIPS, TICKS = 2000, 5, 30
local ORDER = { { 0, 2, 1, 4, 3 }, { 1, 0, 3, 2, 4 }, { 4, 0, 2, 3, 1 }, { 2, 3, 0, 4, 1 } }
local WHITE, YELLOW, GREY, BLUE, GREEN, RED = { 255, 255, 255 }, { 255, 208, 64 }, { 128, 136, 152 }, { 80, 200, 255 }, { 96, 224, 128 }, { 255, 96, 80 }
local place, scene, clip, score, lives, seed, sign, answered, check = "start", 1, 1, 0, 3, 1999, 0, false, 0x811C9DC5
local fps, low = { 0, 0, 0, 0 }, { 0, 0, 0, 0 }
local count, begun, second, second_count, run_begun, run_length = 0, 0, 0, 0, 0, 0

local function mix(v) check = ((check ~ (v & 0xFFFF)) * 0x01000193) & 0xFFFFFFFF end
local function dice(n) seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF return (seed >> 16) % n end
local function text(x, y, t, c, k)
    local w, h = 16 * (k or 1), 32 * (k or 1)
    for i = 1, #t do
        local n = string.byte(t, i) - 32
        if n > 0 and n < 64 then DirkSimple.draw_sprite("font", (n % 16) * 8, (n // 16) * 16, 8, 16, x + (i - 1) * w, y, w, h, c[1], c[2], c[3]) end
    end
end
local function right(x, y, t, c) text(x - #t * 16, y, t, c) end
local function tenths(v) return string.format("%d.%d", v // 10, v % 10) end
local function box(x, y, w, h, c) DirkSimple.draw_sprite("font", 2, 66, 4, 4, x, y, w, h, c[1], c[2], c[3]) end

local function play()
    place = "scene"; answered = false; sign = dice(4)
    DirkSimple.start_clip(FIRST + (scene - 1) * NEXT + ORDER[scene][clip] * CLIP)
end

local function measure(ticks)
    if begun == 0 then begun = ticks; second = ticks; count = 0; second_count = 0; low[scene] = 9999; if run_begun == 0 then run_begun = ticks end return end
    count = count + 1; second_count = second_count + 1
    if second_count == TICKS then
        local f = ticks > second and 10000 * TICKS // (ticks - second) or 0
        if f < low[scene] then low[scene] = f end
        second = ticks; second_count = 0
    end
end

local function show_scene(t)
    -- the sign: which way to go, for one second, and what the player did
    local at = t < 600 and 0 or t < 1500 and 1 or 2
    if at == 1 then
        if not answered and t >= 1000 then answered = true; local hit = dice(8) ~= 0; mix(sign); mix(hit and 1 or 0); score = score + (hit and 100 * (scene + 1) or 0); if not hit then lives = lives + 1 end; mix(score) end
        local c = answered and GREEN or YELLOW
        DirkSimple.draw_sprite("signs", sign * 32, 0, 32, 32, 256, 160, 128, 128, c[1], c[2], c[3])
    end
    box(16, 428, 160, 40, { 16, 24, 40 }); text(24, 436, NAME[scene], YELLOW)
    box(416, 428, 208, 40, { 16, 24, 40 }); for i = 1, 20 do box(422 + i * 10 - 10, 436, 8, 24, i <= (clip - 1) * 4 + 1 + t * 4 // CLIP and YELLOW or { 64, 80, 112 }) end
    box(16, 16, 256, 40, { 16, 24, 40 }); text(24, 24, string.format("SCORE%7d", score), WHITE)
    box(432, 16, 192, 40, { 16, 24, 40 }); text(440, 24, string.format("CLIP %2d/20", (scene - 1) * CLIPS + clip), WHITE)
end

local function show_title()
    text(168, 40, "LASERDISC BENCHMARK", YELLOW)
    text(48, 120, "FOUR SCENES, 10 SECONDS EACH.", WHITE); text(48, 155, "IT PLAYS BY ITSELF,", WHITE); text(48, 190, "NOTHING TO PRESS.", WHITE)
    text(48, 250, "TAKE THE TIME WITH A WATCH FROM", BLUE); text(48, 285, "THE FIRST SCENE TO THE RESULT PAGE.", BLUE)
    text(48, 420, "VERSION", GREY); text(176, 420, tostring(VERSION), WHITE)
end

local function show_result()
    text(168, 20, "LASERDISC BENCHMARK", YELLOW); text(24, 70, "SCENE       GAME FPS    LOWEST", GREY)
    for i = 1, 4 do local y = 73 + i * 32; text(24, y, NAME[i], WHITE); right(344, y, tenths(fps[i]), WHITE); right(504, y, tenths(low[i]), WHITE) end
    text(24, 245, "THE FILMS OF THIS RUN LAST", GREY); right(536, 245, tenths(CLIP * CLIPS * 4 // 100), YELLOW)
    text(24, 277, "SECONDS. YOUR SPEED IN PER CENT =", GREY); text(24, 309, string.format("%d / SECONDS BY WATCH", CLIP * CLIPS * 4 // 10), YELLOW)
    text(24, 354, "SAME RUN CHECK", WHITE); text(264, 354, string.format("%08X", check), WHITE)
    if check == EXPECT then text(24, 386, "AS IT SHOULD BE", GREEN) else text(24, 386, "DIFFERENT!", RED) end
    text(24, 430, "VERSION", GREY); text(152, 430, tostring(VERSION), WHITE)
end

DirkSimple.serialize = function()
    local s = { place, scene, clip, score, lives, seed & 0xFFFF, seed >> 16, sign, answered, check & 0xFFFF, check >> 16, count, begun, second, second_count, run_begun }
    for i = 1, 4 do s[#s + 1] = fps[i]; s[#s + 1] = low[i] end
    return s
end
DirkSimple.unserialize = function(s)
    local n = DirkSimple.to_int
    place, scene, clip, score, lives, sign, answered, count, begun, second, second_count, run_begun = s[1], n(s[2]), n(s[3]), n(s[4]), n(s[5]), n(s[8]), s[9], n(s[12]), n(s[13]), n(s[14]), n(s[15]), n(s[16])
    seed = n(s[6]) | n(s[7]) << 16; check = n(s[10]) | n(s[11]) << 16
    for i = 1, 4 do fps[i] = n(s[15 + i * 2]); low[i] = n(s[16 + i * 2]) end
    return true
end

DirkSimple.tick = function(ticks, sequenceticks, inputs)
    ticks = DirkSimple.truncate(ticks); local t = DirkSimple.truncate(sequenceticks)
    if place == "start" then place = "title"; DirkSimple.start_clip(TITLE)
    elseif place == "title" then
        if t >= 4000 then play() else show_title() end
    elseif place == "scene" then
        measure(ticks)
        if t < CLIP then show_scene(t); return end
        mix(ORDER[scene][clip]); clip = clip + 1
        if clip > CLIPS then
            fps[scene] = ticks > begun and 10000 * count // (ticks - begun) or 0; begun = 0; clip = 1; scene = scene + 1
            if scene > 4 then place = "result"; DirkSimple.show_single_frame(PAGE); return end
        end
        play()
    else show_result() end
end
