-- main.lua: PurMark for the emulator gw-libretro. Same run every time; no button does anything.
-- The pictures are the Dreamcast version's own, drawn when the game was built; here they are played back, the game's rules are calculated and the time is taken.
local S, CHECK = system, "@CHECK@"
local COUNT = { flight = @FLIGHT@, race = @RACE@, crowd = @CROWD@, battle = @BATTLE@, title = @TITLE@, results = @RESULTS@ }
local SCENES, NAMES = { "flight", "race", "crowd", "battle" }, { "FLIGHT", "RACE", "CROWD", "BATTLE" }
local STEPS, SLOT, INTRO = 600, 630, 240

-- pictures: every one belongs to a hidden sprite of its own
local keep = {}
local function picture( name )
  local s = S.newimage(); s.visible = false; s.picture.data = S.loadbin( name )
  keep[ #keep + 1 ] = s; return s.picture, s.width
end
local FILM = {}
for name, n in pairs( COUNT ) do
  local f = { key = picture( name .. "_k" ), d = {}, n = n }
  for i = 0, ( n - 1 ) // 150 do f.d[ i ] = picture( name .. "_d" .. i ) end
  FILM[ name ] = f
end
local P, PW = {}, {}
local function word( name ) P[ name ], PW[ name ] = picture( name ) end
for _, c in ipairs{ "g", "b", "y", "r" } do for ch in ( "0123456789ABCDEF.%-" ):gmatch( "." ) do word( c .. ch:byte() ) end end
for ch in ( "0123456789" ):gmatch( "." ) do word( "G" .. ch:byte() ) end
for _, n in ipairs{ "of", "nobody", "other", "forgive", "right", "wrong", "last", "best" } do word( n ) end

-- what is shown: the whole picture of the group, the points that differ, and above them the words
local back = picture( "back" ); S.setbackground( back )
local key, delta = S.newimage(), S.newimage()
key.layer, delta.layer = 1, 2
key.visible, delta.visible = false, false
local function show( name, i )
  local f = FILM[ name ]; if i >= f.n then i = f.n - 1 end
  key.picture = f.key; key.left = 0; key.top = -240 * ( i // 8 ); key.visible = true
  delta.picture = f.d[ i // 150 ]; delta.left = 0; delta.top = -240 * ( i % 150 ); delta.visible = true
end
local pool, used, before = {}, 0, 0
for i = 1, 160 do local s = S.newimage(); s.visible = false; s.layer = 2 + i; pool[ i ] = s end
local function put( name, x, y )
  used = used + 1
  local s = pool[ used ]
  s.picture = P[ name ]; s.left = x; s.top = y; s.visible = true
end
local function finish()
  for i = used + 1, before do pool[ i ].visible = false end
  before = used; used = 0
end
local function text( c, x, y, t ) -- from x to the right, 7 points a sign; gives the x behind it
  for i = 1, #t do
    local b = t:byte( i ); if b ~= 32 then put( c .. b, x, y ) end
    x = x + 7
  end
  return x
end
local function big( x, y, t ) for i = 1, #t do put( "G" .. t:byte( i ), x, y ); x = x + 14 end return x end

-- ---- the game's rules: the same as on every console of this group (tools/engine/logic.h), and the check number comes from them. Whole numbers only
local NB = 10
local function u8( v ) return v & 255 end
local function u16( v ) return v & 0xffff end
local function s8( v ) v = v & 255; if v > 127 then v = v - 256 end return v end
local function s16( v ) v = v & 0xffff; if v > 32767 then v = v - 65536 end return v end
local rs, step, ck, ch, part, shake, cnt, turn, beat = 0, 0, 0, 0, 0, 0, 0, 0, 0
local x, y, vx, vy, life, sp, sv = {}, {}, {}, {}, {}, {}, {} -- places and speeds: 16 bits, the high byte is the point on the screen
local SEED, FALL, EVERY = { [0] = 0x1D35, 0x7A4B, 0xC0D7, 0x5E19 }, { [0] = -1, 9, 0, 14 }, { [0] = 10, 6, 10, 9 }
local function rnd()
  rs = u16( rs ~ ( rs << 7 ) ); rs = rs ~ ( rs >> 9 ); rs = u16( rs ~ ( rs << 8 ) ); return rs & 255
end
local function logic_start( k )
  part, step, shake = k, 0, 0; rs = SEED[ k ]
  for i = 0, NB - 1 do life[ i ], x[ i ], y[ i ], vx[ i ], vy[ i ] = 0, 0, 0, 0, 0 end
  for i = 0, 23 do sp[ i ], sv[ i ] = s16( ( i - 12 ) * 200 ), 0 end
end
local function born( i )
  local a = rnd(); local b = rnd()
  life[ i ] = part == 3 and 70 or 120
  vx[ i ] = u16( ( ( b & 63 ) - 32 ) * 4 )
  local px, py, v
  if part == 0 then px = a < 160 and a or a - 128; py = 20 + ( b >> 1 ); v = -20
  elseif part == 1 then px = ( ( a & 1 ) ~= 0 and 40 or 100 ) + ( b & 31 ); py = 120 + ( a >> 2 ); v = -200 - a
  elseif part == 2 then px = 30 + ( a >> 1 ); py = 50 + ( b >> 1 ); v = 0
  else px = 24 + ( a & 3 ) * 36 + ( b & 7 ); py = 176; v = -500 - ( b << 1 ) end
  x[ i ], y[ i ], vy[ i ] = u8( px ) << 8, u8( py ) << 8, u16( v )
end
local function sparks_move( fall, bounce )
  for i = NB - 1, 0, -1 do
    if life[ i ] ~= 0 then
      life[ i ] = life[ i ] - 1
      x[ i ] = u16( x[ i ] + vx[ i ] )
      y[ i ] = u16( y[ i ] + vy[ i ] )
      local a = u16( vy[ i ] + u16( fall ) )
      if ( y[ i ] >> 8 ) >= 215 then
        if bounce and ( a & 0x8000 ) == 0 then a = u16( -( a >> 1 ) ) else life[ i ] = 0 end
      end
      vy[ i ] = a
      if ( x[ i ] >> 8 ) >= 159 then life[ i ] = 0 end
    end
  end
end
local function logic()
  cnt = u8( cnt + 1 )
  if cnt >= EVERY[ part ] or step == 0 then
    cnt = 0
    for i = 0, NB - 1 do if life[ i ] == 0 then born( i ); break end end
  end
  sparks_move( FALL[ part ], ( part & 1 ) ~= 0 )
  if step == 0 then turn = 0 else turn = turn + 1; if turn >= NB then turn = 0 end end
  local i = turn
  if life[ i ] ~= 0 then
    local ax, ay, wx, wy = x[ i ] >> 8, y[ i ] >> 8, 0, 0
    for j = 0, NB - 1 do
      if j ~= i and life[ j ] ~= 0 then
        local d = u8( ( x[ j ] >> 8 ) - ax )
        if u8( d + 20 ) <= 40 then
          wx = s16( wx - s8( d ) )
          d = u8( ( y[ j ] >> 8 ) - ay )
          if u8( d + 40 ) <= 80 then wy = s16( wy - s8( d ) ) end
        end
      end
    end
    vx[ i ] = u16( vx[ i ] + wx ); vy[ i ] = u16( vy[ i ] + wy )
  end
  local every = part == 3 and 15 or part == 1 and 20 or 40
  if step == 0 then beat = 0 end
  if beat == 0 then shake = 255; beat = every end
  beat = beat - 1
  shake = shake - ( shake >> 3 )
  local j = ( step & 3 ) * 6 -- 6 of the 24 springs move on
  for _ = 1, 6 do
    local e, v = sp[ j ], sv[ j ]
    v = s16( v - v // 16 ); v = s16( v - e // 64 )
    e = s16( e - sp[ j ~= 0 and j - 1 or 23 ] )
    if e < 128 and e > -128 then v = s16( v + ( e < 0 and -24 or 24 ) ) end
    v = s16( v + ( rnd() & 15 ) - 8 )
    sv[ j ] = v; sp[ j ] = s16( sp[ j ] + v ); j = j + 1
  end
  ck = u16( u16( ( ck << 1 ) | ( ck >> 15 ) ) + x[ i ] + u16( sp[ j - 1 ] ) )
  ch = u16( ( ch << 1 ) | ( ch >> 15 ) ) ~ y[ i ] ~ u16( sv[ j - 1 ] ) ~ shake
  step = step + 1
end

-- ---- the song
local sounds = {}
for i = 0, 5 do local s = S.newsound(); s.data = S.loadbin( "song" .. i .. ".pcm" ); s.loop = false; sounds[ i ] = s end
local function song( i ) S.stopsounds( -1 ); S.playsound( sounds[ i ], 0 ) end

-- ---- the time, by the real clock in whole seconds (the emulator has no finer one): pictures and steps are counted between the moments a second begins
local res = {}
local sec, mark, at, ticks_, secs_, low
local function time_start() sec, mark, at, ticks_, secs_, low = S.now(), false, 0, 0, 0, 999 end
local function time_step( t ) -- t: steps done in this scene
  local now = S.now()
  if now ~= sec then
    local d = now - sec; sec = now
    if mark and d > 0 then
      ticks_, secs_ = ticks_ + t - at, secs_ + d
      local n = ( ( t - at ) + d ) // ( 2 * d ) -- new pictures in a second: one for every 2 steps
      if n < low then low = n end
    end
    mark, at = true, t
  end
end

-- ---- the score, as the Dreamcast version counts it: the mean of the four scenes (every one as a part of full speed), of 1000
local function saved( name ) local v = S.loadvalue( name ); return math.tointeger( tonumber( v ) or 0 ) or 0 end
local last, best, lastbefore, runs = 0, 0, 0, 0
local function finish_run()
  local p, ok = 1.0, true
  for k = 1, 4 do local r = res[ k ]; if r.secs > 0 then p = p * ( r.ticks / r.secs / 60 ) else ok = false end end
  local score = ok and math.floor( p ^ 0.25 * 1000 + 0.5 ) or 0
  if score > 1000 then score = 1000 end
  lastbefore = last
  if score > 0 then
    if score > best then best = score end
    S.savevalue( "last", tostring( score ) ); S.savevalue( "best", tostring( best ) )
  end
  return score
end

-- ---- the result page's numbers
local function tenth( n ) return string.format( "%d.%d", n // 10, n % 10 ) end
local function right( c, x1, y, t ) text( c, x1 - #t * 7, y, t ) end
local score = 0
local function numbers()
  for k = 1, 4 do
    local r, y_ = res[ k ], 70 + ( k - 1 ) * 12
    if r.secs > 0 then
      right( "g", 139, y_, tenth( ( r.ticks * 5 + r.secs // 2 ) // r.secs ) ) -- pictures a second, a picture for every 2 steps
      right( "b", 189, y_, tostring( r.low ) )
      right( "b", 232, y_, string.format( "%d%%", ( r.ticks * 100 + r.secs * 30 ) // ( r.secs * 60 ) ) )
    else
      right( "b", 139, y_, "--" )
    end
    right( "b", 295, y_, "60.0" )
  end
  if score > 0 then
    local t = tostring( score )
    local x_ = ( 320 - #t * 14 - 14 - 100 ) // 2
    x_ = big( x_, 119, t ); put( "of", x_ + 10, 119 )
    if score >= 1000 then put( "nobody", ( 320 - PW.nobody ) // 2, 139 )
    else
      local d = tostring( 1000 - score )
      local w = PW.other + 7 + #d * 7 + 7 + PW.forgive
      local x2 = ( 320 - w ) // 2
      put( "other", x2, 139 ); x2 = text( "r", x2 + PW.other + 6, 139, d ); put( "forgive", x2 + 7, 139 )
    end
  end
  text( "b", 190, 152, lastbefore > 0 and tostring( lastbefore ) or "--" )
  text( "b", 190, 164, best > 0 and tostring( best ) or "--" )
  local c = string.format( "%04X%04X", ch, ck )
  text( "b", 182, 178, c )
  local v = c == CHECK and "right" or "wrong"
  put( v, ( 320 - PW[ v ] ) // 2, 190 )
end

-- ---- what happens in every picture of the screen
local state, tick, k = "first", 0, 1
return function()
  if state == "first" then
    S.setzoom{ 80, 0, 320, 240 } -- the picture behind is 480 wide, ours stands in its middle
    last, best = saved( "last" ), saved( "best" )
    if not S.issoundactive() then S.resumesounds() end
    ck, ch, cnt = 0, 0, 0
    state, tick = "title", 0; song( 0 )
  end
  if state == "title" and tick >= INTRO then state, tick, k = "play", 0, 1 end
  if state == "play" and tick >= SLOT then
    if k < 4 then k, tick = k + 1, 0 else state, tick = "end", 0; score = finish_run(); song( 5 ) end
  end
  if state == "title" then
    show( "title", tick // 2 )
    if last > 0 then
      put( "last", 246, 218 ); right( "y", 309, 218, tostring( last ) )
      put( "best", 246, 228 ); right( "y", 309, 228, tostring( best ) )
    end
  elseif state == "play" then
    if tick == 0 then logic_start( k - 1 ); song( k ); time_start() end
    if tick < STEPS then
      logic()
      time_step( tick + 1 )
      if tick == STEPS - 1 then res[ k ] = { ticks = ticks_, secs = secs_, low = low == 999 and 0 or low } end
    end
    show( SCENES[ k ], tick // 2 )
  else
    show( "results", tick // 2 )
    numbers()
  end
  finish(); tick = tick + 1
  return true
end
