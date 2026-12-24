-- main.lua: a benchmark game for the emulator gw-libretro. Same run every time; no button does anything
local S, CHECK, ONLY = system, "@CHECK@", @ONLY@
local SIN, MAZE = {[0]=@SIN@}, {[0]=@MAZE@}
local W, H, X0, BW = 480, 360, 160, 800      -- the window, where it begins, and the whole width
local STEPS, NAMES = 630, { "FLIGHT", "RACE", "CROWD", "BATTLE" }

-- pictures: every one belongs to a hidden sprite of its own, as in the games for this emulator
local keep, P, PW = {}, {}, {}
local function load_picture( name )
  local s = S.newimage(); s.visible = false; s.picture.data = S.loadbin( name )
  keep[ #keep + 1 ] = s; P[ name ] = s.picture; PW[ name ] = s.width
end
local function several( name, last ) for i = 0, last do load_picture( name .. i ) end end
several( "land", 83 ); several( "road", 83 ); several( "floor", 3 ); several( "wall", 179 ); several( "l", 63 )
several( "tree", 8 ); several( "car", 8 ); several( "robot", 8 ); several( "ufo", 8 ); several( "ship", 4 ); several( "crit", 3 ); several( "crys", 3 ); several( "flake", 1 ); several( "bar", 1 )
for _, n in ipairs{ "sky", "hills", "cloud", "cloud2", "hall", "me", "glow", "spark", "boom", "back" } do load_picture( n ) end
local LAND, ROAD, WALL, TREE, CAR, ROBOT, UFO, SHIP, CRIT, CRYS, FLAKE, FLOOR, LETTER, BAR = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}
for name, t in pairs{ land = LAND, road = ROAD, wall = WALL, tree = TREE, car = CAR, robot = ROBOT, ufo = UFO, ship = SHIP, crit = CRIT, crys = CRYS, flake = FLAKE, floor = FLOOR, l = LETTER, bar = BAR } do
  local i = 0
  while P[ name .. i ] do t[ i ] = name .. i; i = i + 1 end
end

-- sprites that are shown: taken one after another in every picture, the later ones lie in front
local pool, used, before = {}, 0, 0
for i = 1, 300 do local s = S.newimage(); s.visible = false; s.layer = i; pool[ i ] = s end
local function put( name, x, y )
  if x < 0 or x + PW[ name ] > BW or used >= 300 then return end
  used = used + 1
  local s = pool[ used ]
  s.picture = P[ name ]; s.left = x; s.top = y; s.visible = true
end
local function finish()
  for i = used + 1, before do pool[ i ].visible = false end
  before = used; used = 0
end

-- a picture's text; the size of a letter is 14 by 20
local function text( x, y, t )
  for i = 1, #t do
    local c = t:byte( i ) - 32
    if c > 0 then put( LETTER[ c ], X0 + x + i * 14 - 14, y ) end
  end
end

local sounds = {}
for _, n in ipairs{ "tune", "zap", "boom" } do local s = S.newsound(); s.data = S.loadbin( n .. ".pcm" ); s.loop = n == "tune"; sounds[ n ] = s end

local seed, check, score, step, part, state, clock, ticks
local count = {}
local function rnd( n ) seed = ( seed * 1103515245 + 12345 ) & 0x7fffffff; return ( seed >> 8 ) % n end
local function add( v ) check = ( check * 31 + v ) & 0xffffffff end
local function sin( a ) return SIN[ a & 255 ] end

-- ground and things on it: z is how far away, 10 (near) to 460
local K = 2100
local function line( z ) return K // z - 9 end
local function size( z ) local n = 1080 // z; if n > 95 then return 8 elseif n > 69 then return 7 elseif n > 50 then return 6 elseif n > 36 then return 5 elseif n > 26 then return 4 elseif n > 19 then return 3 elseif n > 14 then return 2 elseif n > 8 then return 1 end return 0 end
local function stand( list, x, y, k ) -- on the middle of its lower edge
  local n = list[ k ]; put( n, x - PW[ n ] // 2, y - ( PW[ n ] * 9 // 10 ) )
end
local things, others, dots, figs, robots = {}, {}, {}, {}, {}
local cam, pos, turn, px, py, look, shot, sx, noise

local function begin()
  seed, score, cam, pos, turn, shot, sx, noise = 77 + part, 0, 0, 0, 0, 0, 0, 0
  for i = 1, 44 do things[ i ] = { z = i * 10 + 6, x = ( rnd( 900 ) - 450 ), side = i & 1 } end
  for i = 1, 12 do others[ i ] = { z = i * 34, x = rnd( 300 ) - 150, a = rnd( 256 ), hit = 0 } end
  for i = 1, 120 do dots[ i ] = { x = rnd( 560 ), y = rnd( 340 ), v = 1 + rnd( 3 ) } end
  for i = 1, 68 do figs[ i ] = { x = 20 + rnd( 430 ), y = 70 + rnd( 260 ), dx = rnd( 2 ) * 2 - 1, dy = rnd( 2 ) * 2 - 1, hop = 0 } end
  px, py, look = 24 * 256, 24 * 256, 40
  for i = 1, 32 do
    local r = { hit = 0 }
    repeat r.x = ( rnd( 14 ) + 1 ) * 4096 + 2048; r.y = ( rnd( 14 ) + 1 ) * 4096 + 2048 until MAZE[ ( r.y >> 12 ) * 16 + ( r.x >> 12 ) ] == 0
    robots[ i ] = r
  end
end

local function play( name ) S.playsound( sounds[ name ], name == "zap" and 1 or 2 ) end

local function behind( shift )
  put( "sky", X0, 0 ); put( "hills", shift % 80, 97 )
  put( "cloud", 100 + ( step // 3 ) % 560, 12 ); put( "cloud2", 90 + ( step // 5 + 260 ) % 600, 52 ); put( "cloud", 100 + ( step // 4 + 330 ) % 560, 40 )
end
local function far( a, b ) return a.z > b.z end

local function flight()
  cam = cam + sin( step ) // 700; pos = pos + 3
  behind( cam // 8 )
  for d = 0, 41 do
    local h = d * 5 + 9; local z = K / h
    local per = math.max( 4, 80 * h * 19 // ( 214 * 10 ) ); if per > 150 then per = 150 end
    put( LAND[ d * 2 + ( ( ( K * 4 // h + pos * 2 ) >> 5 ) & 1 ) ], ( cam * h // 60 ) % per, 150 + d * 5 )
  end
  for i = 1, #things do
    local t = things[ i ]; t.z = t.z - 1
    if t.z < 10 then t.z = t.z + 440; t.x = rnd( 2400 ) - 1200; score = score + 1 end
  end
  table.sort( things, far )
  for i = 1, #things do
    local t = things[ i ]; local x = X0 + 240 + ( t.x * 12 + cam * 4 ) * 10 // ( t.z * 6 ) ; add( x )
    if x > 60 and x < 740 then stand( TREE, x, 152 + line( t.z ), size( t.z ) ) end
  end
  for i = 1, #others do
    local o = others[ i ]; o.z = o.z - ( step & 1 )
    if o.z < 12 then o.z = 400; o.x = rnd( 300 ) - 150; o.hit = 0 end
    local x = X0 + 240 + ( o.x + sin( o.a + step * 2 ) // 60 ) * 40 // ( o.z + 10 ) * 2; local y = 120 + sin( o.a + step * 3 ) // 200 - 400 // o.z; add( x + y )
    if o.hit > 0 then o.hit = o.hit - 1; stand( { [ 0 ] = "boom" }, x, y + 30, 0 ); if o.hit == 0 then o.z = 400 end
    else
      put( UFO[ size( o.z ) ], x - 20, y )
      if shot > 0 and o.z < 90 and math.abs( x - sx ) < 30 then o.hit = 14; shot = 0; score = score + 5; play( "boom" ) end
    end
  end
  local shx = X0 + 240 + sin( step * 2 ) // 34; local shy = 250 + sin( step * 3 ) // 260
  if shot > 0 then shot = shot - 1; put( "glow", sx - 20, shy - ( 24 - shot ) * 9 - 12 ); put( "spark", sx - 9, shy - ( 24 - shot ) * 9 )
  elseif step % 40 == 0 then shot = 24; sx = shx; play( "zap" ) end
  local tilt = ( sin( step * 2 + 64 ) + 4096 ) * 5 // 8193; put( SHIP[ 4 - tilt ], shx - 45, shy ); add( shx )
  for i = 1, #dots do local f = dots[ i ]; f.y = f.y + f.v; f.x = f.x + sin( step + i * 9 ) // 2500; if f.y > 340 then f.y = 0; f.x = rnd( 560 ) end; put( FLAKE[ f.v == 3 and 1 or 0 ], 120 + f.x % 560, f.y ) end
end

local function race()
  pos = pos + 4; turn = sin( step ) + sin( step * 2 + 40 ) // 2
  behind( pos // 40 + turn // 100 )
  local at = {}
  for d = 0, 41 do
    local h = d * 5 + 9; local e = 41 - d
    local x = 80 + ( turn * e * e ) // 86000; if x < 0 then x = 0 elseif x > 160 then x = 160 end
    at[ d ] = x; put( ROAD[ d * 2 + ( ( ( K * 6 // h + pos * 3 ) >> 5 ) & 1 ) ], x, 150 + d * 5 ); add( x )
  end
  for i = 1, #things do local t = things[ i ]; t.z = t.z - 2; if t.z < 10 then t.z = t.z + 440; t.x = rnd( 200 ) end end
  for i = 1, #others do
    local o = others[ i ]; o.z = o.z - ( ( step + i ) % 3 == 0 and 1 or 0 ) * ( i % 3 + 1 )
    if o.z < 12 then o.z = 420; o.x = rnd( 3 ) - 1; score = score + 1 end
  end
  table.sort( things, far ); table.sort( others, far )
  local i, j = 1, 1
  while i <= #things or j <= #others do -- the farthest first
    local t, o = things[ i ], others[ j ]
    if o and ( not t or o.z >= t.z ) then
      local d = line( o.z ); local x = at[ math.min( 41, math.max( 0, d // 5 ) ) ] + 320 + ( o.x % 3 - 1 ) * ( d + 9 ) * 6 // 10; add( x ); stand( CAR, x, 154 + d, size( o.z ) ); j = j + 1
    else
      local d = line( t.z ); local w = ( d + 9 ) * ( 150 + t.x ) // 100; local x = at[ math.min( 41, math.max( 0, d // 5 ) ) ] + 320 + ( t.side == 1 and w or -w ); add( x )
      if x > 60 and x < 740 then stand( TREE, x, 152 + d, size( t.z ) ) end; i = i + 1
    end
  end
  put( "me", X0 + 240 - 55 + turn // 300, 256 + ( step >> 2 & 1 ) )
end

local function low( a, b ) return a.y < b.y or ( a.y == b.y and a.x < b.x ) end
local function crowd()
  pos = pos + 1
  local y = -( pos // 2 % 96 )
  for r = 0, 19 do local t = y + r * 24; if t > -24 and t < H then put( FLOOR[ r & 3 ], 80 + ( pos % 80 ), t ) end end
  for i = 1, #figs do
    local f = figs[ i ]; f.x = f.x + f.dx * 2; f.y = f.y + f.dy
    if f.x < 0 then f.dx = 1 elseif f.x > 430 then f.dx = -1 end
    if f.y < 60 then f.dy = 1 elseif f.y > 345 then f.dy = -1 end
    if f.hop > 0 then f.hop = f.hop - 1 elseif rnd( 50 ) == 0 then f.hop = 31; f.dx = rnd( 2 ) * 2 - 1; f.dy = rnd( 2 ) * 2 - 1 end
  end
  local n = 0
  for i = 2, #figs do -- who meets jumps apart
    local a = figs[ i ]
    for j = 1, i - 1 do
      local b = figs[ j ]
      if math.abs( a.x - b.x ) < 22 and math.abs( a.y - b.y ) < 12 then
        if a.x >= b.x then a.dx, b.dx = 1, -1 else a.dx, b.dx = -1, 1 end
        if a.y >= b.y then a.dy, b.dy = 1, -1 else a.dy, b.dy = -1, 1 end
        if a.hop == 0 then a.hop = 31; n = n + 1 end
      end
    end
  end
  score = score + n; if n > 0 and step % 8 == 0 then play( "zap" ) end
  table.sort( figs, low )
  for i = 1, 16 do put( CRYS[ ( step // 6 + i ) & 3 ], X0 + ( i * 71 - pos % 71 * 1 + 30 ) % 440, 40 + i * 37 % 300 ) end
  for i = 1, #figs do local f = figs[ i ]; add( f.x * 7 + f.y ); put( CRIT[ ( step // 5 + i ) & 3 ], X0 + f.x - 10, f.y - 48 - ( f.hop * ( 31 - f.hop ) >> 3 ) ) end
end

local function wall( x, y ) return MAZE[ ( y >> 12 & 15 ) * 16 + ( x >> 12 & 15 ) ] == 1 end
local depth = {}
local function ray( a ) -- how far it is to the wall, which side of the stone, which half
  local dx, dy = sin( a + 64 ) >> 4, sin( a ) >> 4; local x, y = px * 1, py * 1
  for n = 1, 160 do
    local ox = x; x = x + dx; y = y + dy
    if wall( x, y ) then local s = ( ( ox ~ x ) >> 12 ~= 0 ) and 1 or 0; return n, s, ( ( s == 1 and y or x ) >> 10 ) & 1 end
  end
  return 160, 0, 0
end
local function battle()
  local a = look
  if wall( px + sin( a + 64 ), py + sin( a ) ) or wall( px + ( sin( a + 80 ) >> 2 ), py + ( sin( a + 16 ) >> 2 ) ) or wall( px + ( sin( a + 48 ) >> 2 ), py + ( sin( a - 16 ) >> 2 ) ) then look = look + 2; turn = turn + 1
  else px = px + ( sin( a + 64 ) >> 6 ); py = py + ( sin( a ) >> 6 ); if step % 90 > 70 then look = look - 1 end end
  look = look & 255; add( px ); add( py ); add( look )
  put( "hall", X0, 0 )
  for c = 0, 119 do
    local n, s, t = ray( look + ( c * 32 - 1904 ) // 100 )
    local f = n * ( sin( ( c * 32 - 1904 ) // 100 + 64 ) ); add( n ); depth[ c ] = f // 4096
    local h = 2600 // math.max( 1, f // 4096 ) // 8; if h > 44 then h = 44 end
    put( WALL[ h * 4 + s * 2 + t ], X0 + c * 4, 180 - ( h + 1 ) * 4 )
  end
  if step % 12 == 10 then -- one comes into view, in the middle of the free way ahead
    local v = look + rnd( 25 ) - 12; local n = ray( v ); local r = robots[ step // 12 % #robots + 1 ]
    if n > 24 and r.hit == 0 then r.x = px + ( sin( v + 64 ) >> 4 ) * ( n * 3 // 4 ); r.y = py + ( sin( v ) >> 4 ) * ( n * 3 // 4 ) end
  end
  local seen = {}
  for i = 1, #robots do
    local r = robots[ i ]
    -- turned into the direction of view
    local dx, dy = r.x - px, r.y - py; local cx, cy = sin( look + 64 ), sin( look )
    local z = ( dx * cx + dy * cy ) >> 20; local q = ( dy * cx - dx * cy ) >> 12
    if z > 6 and z < 150 then seen[ #seen + 1 ] = { z = z, x = 240 + q * 2 // z , r = r } end
    if r.hit > 0 then r.hit = r.hit - 1; if r.hit == 0 then repeat r.x = ( rnd( 14 ) + 1 ) * 4096 + 2048; r.y = ( rnd( 14 ) + 1 ) * 4096 + 2048 until not wall( r.x, r.y ) end
    else
      local nx, ny = r.x + ( ( step // 64 + i ) % 2 * 2 - 1 ) * 24, r.y + ( ( step // 128 + i ) % 2 * 2 - 1 ) * 24
      if not wall( nx, r.y ) then r.x = nx end; if not wall( r.x, ny ) then r.y = ny end
    end
    add( r.x + r.y )
  end
  table.sort( seen, function( u, v ) return u.z > v.z or ( u.z == v.z and u.x < v.x ) end )
  for i = math.max( 1, #seen - 9 ), #seen do -- no more than ten, the emulator keeps only so many points
    local v = seen[ i ]
    if v.x > 20 and v.x < 460 and depth[ v.x // 4 ] > v.z then
      local y = 180 + 1150 // v.z; if y > 356 then y = 356 end
      add( v.x )
      if v.r.hit > 0 then put( "boom", X0 + v.x - 35, y - 70 ); put( "glow", X0 + v.x - 20, y - 60 ) else stand( ROBOT, X0 + v.x, y, size( v.z * 10 // 14 + 1 ) ) end
      if v.r.hit == 0 and math.abs( v.x - 240 ) < 40 and shot == 0 and step % 60 > 52 then shot = 16; v.r.hit = 24; score = score + 10; play( "boom" ) end
    end
  end
  if shot > 0 then shot = shot - 1; put( "glow", X0 + 220, 190 + shot * 6 ); put( "spark", X0 + 231, 200 + shot * 6 ) end
end

local SCENES = { [ 0 ] = flight, race, crowd, battle }
local function title()
  put( "back", 0, 0 ); text( 60, 60, "GAME & WATCH CORE BENCHMARK" ); text( 60, 100, "VERSION 2" )
  text( 60, 160, "FOUR SCENES, 42 SECONDS" ); text( 60, 190, "IT PLAYS BY ITSELF" ); text( 60, 220, "THE RESULTS STAY AT THE END" )
end
local function result()
  put( "back", 0, 0 ); text( 40, 30, "RESULTS, VERSION 2" )
  text( 40, 74, "SCENE      PICTURES MADE" )
  for i = 1, 4 do text( 40, 74 + i * 26, string.format( "%-14s%d", NAMES[ i ], count[ i ] ) ) end
  text( 40, 220, string.format( "REAL TIME  %d SECONDS", clock ) ); text( 40, 246, string.format( "SPEED      %d %%", clock > 0 and ( 4200 + clock // 2 ) // clock or 0 ) )
  text( 40, 286, "CHECK      " .. string.format( "%08X", check ) ); text( 40, 312, string.format( "%08X", check ) == CHECK and "AS IT SHOULD BE" or "NOT AS IT SHOULD BE" )
end

check, state, ticks, step, part = 0, "first", 0, 0, 0
S.setbackground( P.back ); if not S.issoundactive() then S.resumesounds() end
return function()
  if state == "first" then S.setzoom{ X0, 0, W, H }; title(); finish(); state = "title"
  elseif state == "title" then
    ticks = ticks + 1
    if ticks == 240 then state = "play"; if ONLY < 4 then part = ONLY end; begin(); clock = S.now(); S.playsound( sounds.tune, 0 ) end
  elseif state == "play" then
    SCENES[ part ](); add( score )
    if step < 90 then text( 12, 330, NAMES[ part + 1 ] ) end
    for i = 0, 9 do put( BAR[ step * 10 // STEPS > i and 1 or 0 ], X0 + 340 + i * 13, 342 ) end
    finish(); step = step + 1; count[ part + 1 ] = step
    if step == STEPS then
      step = 0
      if ONLY > 3 then part = part + 1 end
      if part == 4 then state = "end"; clock = S.now() - clock; S.stopsounds( -1 ) else begin() end
    end
  elseif state == "end" then result(); finish(); state = "still" end
  return true
end
