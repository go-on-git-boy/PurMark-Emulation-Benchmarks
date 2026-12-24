' main.brs : Roku Benchmark, version 1. Four scenes that always play the same. Everything that decides something is a whole number, fractions are only used for drawing
sub Main()
    port = CreateObject("roMessagePort")
    scr = CreateObject("roScreen", true, 1280, 720)
    scr.SetMessagePort(port)
    scr.SetAlphaEnable(true)
    g = {scr: scr, port: port, sn: Sines(), mz: Maze(), a: 0, b: 0, rs: 1, clock: CreateObject("roTimespan"), fps: [0, 0, 0, 0], low: [0, 0, 0, 0], names: ["FLIGHT", "RACE", "CROWD", "BATTLE"]}
    g.pic = {}
    for each n in ["sky0", "sky1", "sky2", "sky3", "floor3", "hill0", "hill1", "hill2", "hill3", "ship0", "ship1", "ship2", "cloud", "spark", "light", "car0", "car1", "car2", "car3", "tree", "sign", "people", "ground", "plank", "wall0", "wall1", "wall2", "wall3", "wall4", "wall5", "robot", "letters", "letters1", "letters2", "letters3", "letters4"]
        g.pic[n] = CreateObject("roBitmap", "pkg:/images/" + n + ".png")
    end for
    g.font = []
    for each n in ["letters", "letters1", "letters2", "letters3", "letters4"]
        f = []
        for i = 0 to 63
            f.push(CreateObject("roRegion", g.pic[n], (i mod 16) * 24, (i \ 16) * 32, 24, 32))
        end for
        g.font.push(f)
    end for
    g.tune = CreateObject("roAudioResource", "pkg:/sound/tune.wav")
    Title(g)
    start = CreateObject("roTimespan")
    start.mark()
    for k = 0 to 3
        Scene(g, k)
    end for
    g.total = start.TotalMilliseconds()
    Result(g)
    while true
        msg = wait(0, port)
    end while
end sub

' ---- what all scenes use
function Rand(g as object) as integer
    g.rs = (g.rs * 25173 + 13849) and 65535
    return g.rs \ 256
end function

sub Add(g as object, v as integer)
    g.a = (g.a * 33 + (v and 65535)) and 65535
    g.b = (g.b * 5 + g.a) and 65535
end sub

function Hex4(v as integer) as string
    d = "0123456789ABCDEF"
    return mid(d, (v \ 4096) + 1, 1) + mid(d, ((v \ 256) and 15) + 1, 1) + mid(d, ((v \ 16) and 15) + 1, 1) + mid(d, (v and 15) + 1, 1)
end function

sub Text(g as object, x as integer, y as integer, c as integer, t as string)
    f = g.font[c]
    for i = 1 to len(t)
        k = asc(ucase(mid(t, i, 1))) - 32
        if k > 0 then g.scr.DrawObject(x, y, f[k])
        x = x + 24
    end for
end sub

function Tenths(v as integer) as string
    return (v \ 10).toStr() + "." + (v mod 10).toStr()
end function

sub Sky(g as object, n as string)
    g.scr.DrawScaledObject(0, 0, 80, 1, g.pic[n])
end sub

' a row of hills that goes by without an end
sub Hills(g as object, n as string, x as integer, y as integer)
    x = x mod 1280
    g.scr.DrawObject(-x, y, g.pic[n])
    if x > 0 then g.scr.DrawObject(1280 - x, y, g.pic[n])
end sub

' ---- a scene: 630 steps, 60 a second. Pictures are left out when the time runs away, steps never
sub Scene(g as object, k as integer)
    n = 630
    g.rs = k * 7919 + 1
    g.k = k
    if k = 0 then
        FlightIn(g)
    else if k = 1 then
        RaceIn(g)
    else if k = 2 then
        CrowdIn(g)
    else
        BattleIn(g)
    end if
    c = g.clock
    c.mark()
    g.tune.Trigger(75)
    drawn = 0
    worst = 999
    lastT = 0
    lastN = 0
    left = 0
    for s = 0 to n - 1
        g.step = s
        if k = 0 then
            Flight(g)
        else if k = 1 then
            Race(g)
        else if k = 2 then
            Crowd(g)
        else
            Battle(g)
        end if
        t = c.TotalMilliseconds()
        if t < (s + 1) * 50 \ 3 or left >= 9 or s = n - 1 then
            left = 0
            if k = 0 then
                FlightOut(g)
            else if k = 1 then
                RaceOut(g)
            else if k = 2 then
                CrowdOut(g)
            else
                BattleOut(g)
            end if
            Bar(g, n)
            g.scr.SwapBuffers()
            drawn = drawn + 1
        else
            left = left + 1
        end if
        t = c.TotalMilliseconds()
        while t < (s + 1) * 50 \ 3
            sleep(1)
            t = c.TotalMilliseconds()
        end while
        if t - lastT >= 1000 then
            f = (drawn - lastN) * 10000 \ (t - lastT)
            if f < worst then worst = f
            lastT = t
            lastN = drawn
        end if
        if s mod 30 = 29 then SceneSum(g)
    end for
    t = c.TotalMilliseconds()
    g.fps[k] = (drawn * 10000 + t \ 2) \ t
    if worst > g.fps[k] then worst = g.fps[k]
    g.low[k] = worst
end sub

sub SceneSum(g as object)
    for i = 0 to g.x.count() - 1
        Add(g, g.x[i])
        Add(g, g.y[i])
        Add(g, g.vx[i])
    end for
    Add(g, g.rs)
end sub

sub Bar(g as object, n as integer)
    g.scr.DrawRect(0, 664, 1280, 56, &h000000B0)
    Text(g, 40, 676, 1, g.names[g.k])
    g.scr.DrawRect(640, 686, 600, 12, &hFFFFFF40)
    g.scr.DrawRect(640, 686, 600 * (g.step + 1) \ n, 12, &hFFD750FF)
end sub

' ---- FLIGHT: ships that turn, over three rows of hills. Places are 16 parts of a point
sub FlightIn(g as object)
    g.x = []
    g.y = []
    g.vx = []
    g.a8 = []
    g.turn = []
    g.sx = []
    g.sy = []
    g.st = []
    for i = 0 to 119
        g.x.push(Rand(g) * 80)
        g.y.push(Rand(g) * 40 + 400)
        g.vx.push(i mod 3)
        g.a8.push(Rand(g))
        g.turn.push((Rand(g) and 3) - 1)
    end for
    for i = 0 to 239
        g.sx.push(0)
        g.sy.push(0)
        g.st.push(0)
    end for
    g.ns = 0
end sub

sub Flight(g as object)
    sn = g.sn
    for i = 0 to 119
        if (Rand(g) and 63) = 0 then g.turn[i] = (Rand(g) and 7) - 3
        a = g.a8[i]
        if ((g.step + i) and 1) = 0 then a = (a + g.turn[i] + 256) and 255
        g.a8[i] = a
        v = 5 + (i and 3)
        x = g.x[i] + sn[a] * v \ 32
        y = g.y[i] - sn[(a + 64) and 255] * v \ 32
        if x < -1600 then x = x + 23680
        if x > 22080 then x = x - 23680
        if y < 400 then
            y = 400
            g.a8[i] = (128 - a + 256) and 255
        else if y > 10000 then
            y = 10000
            g.a8[i] = (128 - a + 256) and 255
        end if
        g.x[i] = x
        g.y[i] = y
        if ((g.step + i) and 7) = 0 then
            j = g.ns
            g.sx[j] = x \ 16
            g.sy[j] = y \ 16
            g.st[j] = 16
            g.ns = (j + 1) mod 240
        end if
    end for
    for j = 0 to 239
        if g.st[j] > 0 then g.st[j] = g.st[j] - 1
    end for
end sub

sub FlightOut(g as object)
    s = g.scr
    p = g.pic
    Sky(g, "sky0")
    Hills(g, "hill0", g.step, 330)
    Hills(g, "hill1", g.step * 5 \ 2, 420)
    for i = 0 to 7
        x = ((i * 331 + 2000 - g.step * (3 + (i and 3)) \ 2) mod 1700) - 400
        s.DrawScaledObject(x, 20 + i * 38, 1.0 + (i and 3) * 0.4, 1.0 + (i and 1) * 0.5, p.cloud)
    end for
    Hills(g, "hill2", g.step * 11 \ 2, 500)
    for j = 0 to 239
        t = g.st[j]
        if t > 0 then
            z = (20 - t) / 14.0
            s.DrawScaledObject(g.sx[j] - 32 * z, g.sy[j] - 32 * z, z, z, p.spark, &hFFFFFF00 + t * 12)
        end if
    end for
    q = [p.ship0, p.ship1, p.ship2]
    for i = 0 to 119
        ' the picture turns around its middle: where does its corner go?
        a = g.a8[i]
        c = g.sn[(a + 64) and 255] / 256.0
        e = g.sn[a] / 256.0
        s.DrawRotatedObject(g.x[i] / 16 - 48 * c + 48 * e, g.y[i] / 16 - 48 * e - 48 * c, -a * 1.40625, q[i mod 3])
    end for
end sub

' ---- RACE: a road with bends, drawn line by line
sub RaceIn(g as object)
    g.x = []
    g.y = []
    g.vx = []
    g.kind = []
    for i = 0 to 79
        g.y.push(400 + i * 100)
        if i < 16 then
            g.kind.push(i and 3)
            g.x.push(((i * 5) mod 3 - 1) * 150)
            g.vx.push(12 + (Rand(g) and 7))
            g.y[i] = 700 + i * 490
        else
            g.kind.push(4 + (i and 1))
            if (i and 2) = 0 then g.x.push(-420 - Rand(g)) else g.x.push(420 + Rand(g))
            g.vx.push(30)
        end if
    end for
    g.way = 0
    g.bend = 0
    g.aim = 0
    g.off = 0
    g.zt = []
    for i = 0 to 179
        g.zt.push(48000 \ (i * 2 + 6))
    end for
end sub

sub Race(g as object)
    if g.step mod 90 = 0 then g.aim = Rand(g) - 128
    if g.bend < g.aim then g.bend = g.bend + 2
    if g.bend > g.aim then g.bend = g.bend - 2
    g.way = g.way + 30
    g.off = g.off + g.bend \ 16
    for i = 0 to 79
        z = g.y[i] - g.vx[i]
        if z < 130 then
            z = z + 8000
            if i < 16 then
                g.x[i] = ((Rand(g) mod 3) - 1) * 150
                g.vx[i] = 12 + (Rand(g) and 7)
            end if
        end if
        g.y[i] = z
        if i < 16 and ((g.step + i * 7) and 127) = 0 then g.x[i] = ((Rand(g) mod 3) - 1) * 150
    end for
end sub

sub RaceOut(g as object)
    s = g.scr
    Sky(g, "sky1")
    Hills(g, "hill0", 128000 + g.off * 1, 150)
    Hills(g, "hill1", 128000 + g.off * 2, 180)
    zt = g.zt
    way = g.way
    bend = g.bend
    for i = 0 to 179
        z = zt[i]
        y = 360 + i * 2
        w = 96000 \ z
        c = 640 + bend * z \ 500 * z \ 1000 \ 4
        m = ((z + way) \ 300) and 1
        if m = 1 then
            s.DrawRect(0, y, 1280, 2, &h3C9A46FF)
            s.DrawRect(c - w - w \ 8, y, w * 2 + w \ 4, 2, &hD23C32FF)
        else
            s.DrawRect(0, y, 1280, 2, &h469F50FF)
            s.DrawRect(c - w - w \ 8, y, w * 2 + w \ 4, 2, &hF0F0F0FF)
        end if
        s.DrawRect(c - w, y, w * 2, 2, &h5A5A64FF)
        if m = 1 then
            s.DrawRect(c - w \ 3 - w \ 60, y, w \ 30 + 1, 2, &hF0F0F0FF)
            s.DrawRect(c + w \ 3 - w \ 60, y, w \ 30 + 1, 2, &hF0F0F0FF)
        end if
    end for
    ' the things beside and on the road, the far ones first
    o = []
    for i = 0 to 79
        z = g.y[i]
        j = i
        o.push(i)
        while j > 0
            if g.y[o[j - 1]] >= z then exit while
            o[j] = o[j - 1]
            j = j - 1
        end while
        o[j] = i
    end for
    q = [g.pic.car0, g.pic.car1, g.pic.car2, g.pic.car3, g.pic.tree, g.pic.sign]
    for j = 0 to 79
        i = o[j]
        z = g.y[i]
        k = g.kind[i]
        if z < 7000 then
            y = 360 + 48000 \ z - 6
            c = 640 + bend * z \ 500 * z \ 1000 \ 4
            f = 320.0 / z
            if k < 4 then
                s.DrawScaledObject(c + g.x[i] * f - 96 * f, y - 144 * f, f * 1.5, f * 1.5, q[k])
            else if k = 4 then
                s.DrawScaledObject(c + g.x[i] * f - 240 * f, y - 600 * f, f * 3, f * 3, q[k])
            else
                s.DrawScaledObject(c + g.x[i] * f - 90 * f, y - 360 * f, f * 3, f * 3, q[k])
            end if
        end if
    end for
    s.DrawScaledObject(640 - 112 + bend \ 6, 500, 1.75, 1.75, g.pic.car0)
end sub

' ---- CROWD: many people on five floors, lamps
sub CrowdIn(g as object)
    g.x = []
    g.y = []
    g.vx = []
    g.wait = []
    g.up = []
    for i = 0 to 299
        g.x.push(((i mod 60) * 21 + (Rand(g) and 15)))
        g.y.push(0)
        g.vx.push((Rand(g) and 1) + 1)
        if (Rand(g) and 1) = 0 then g.vx[i] = -g.vx[i]
        g.wait.push(0)
        g.up.push(0)
    end for
    r = g.pic.people
    g.man = []
    for i = 0 to 23
        g.man.push(CreateObject("roRegion", r, (i mod 6) * 64, (i \ 6) * 88, 64, 88))
    end for
end sub

sub Crowd(g as object)
    x = g.x
    vx = g.vx
    for i = 0 to 299
        a = x[i] + vx[i]
        if a < -60 then a = a + 1340
        if a > 1280 then a = a - 1340
        x[i] = a
        if g.y[i] > 0 or g.up[i] > 0 then
            g.y[i] = g.y[i] + g.up[i]
            g.up[i] = g.up[i] - 1
            if g.y[i] <= 0 then
                g.y[i] = 0
                g.up[i] = 0
            end if
        else if (Rand(g) and 127) = 0 then
            g.up[i] = 9
        end if
        if g.wait[i] > 0 then
            g.wait[i] = g.wait[i] - 1
        else if ((i + g.step) and 7) = 0 then
            ' does somebody of the same floor stand in the way?
            f = i \ 60 * 60
            for j = f to f + 59
                d = x[j] - a
                if d > -16 and d < 16 and j <> i then
                    vx[i] = -vx[i]
                    g.wait[i] = 48
                    exit for
                end if
            end for
        end if
    end for
end sub

sub CrowdOut(g as object)
    s = g.scr
    Sky(g, "sky2")
    Hills(g, "hill3", g.step, 300)
    Hills(g, "hill2", g.step * 5 \ 2, 460)
    k = (g.step * 3 \ 2) and 127
    for f = 0 to 3
        for i = 0 to 10
            s.DrawObject(i * 128 - k, 130 + f * 112, g.pic.plank)
        end for
    end for
    for i = 0 to 10
        s.DrawObject(i * 128 - k, 578, g.pic.ground)
        s.DrawObject(i * 128 - k, 578, g.pic.plank)
    end for
    for i = 0 to 299
        p = ((g.step + i * 3) \ 8) and 3
        s.DrawObject(g.x[i], 45 + (i \ 60) * 112 - g.y[i], g.man[p * 6 + (i mod 6)])
    end for
    for i = 0 to 7
        a = (g.step * (2 + (i and 1)) \ 2 + i * 40) and 255
        c = g.sn[a] / 256.0
        s.DrawRotatedObject(90 + i * 160, -20, c * 28, g.pic.light)
        s.DrawScaledObject(90 + i * 160 - 32, 10, 3, 2.6, g.pic.light, &hFFFFFF70)
    end for
end sub

' ---- BATTLE: through a maze, a ray for each of 160 stripes. A field is 256 wide
sub BattleIn(g as object)
    g.x = []
    g.y = []
    g.vx = []
    g.life = []
    g.vy = []
    for i = 0 to 31
        g.x.push(0)
        g.y.push(0)
        g.vx.push(0)
        g.vy.push(0)
        g.life.push(0)
        if i < 16 then
            x = 0
            y = 0
            while g.mz[y * 16 + x] <> 0 or x + y < 5
                x = Rand(g) and 15
                y = Rand(g) and 15
            end while
            g.x[i] = x * 256 + 128
            g.y[i] = y * 256 + 128
            g.vx[i] = Rand(g) and 3
        end if
    end for
    g.px = 384
    g.py = 384
    g.dir = 0
    g.turnn = 0
    g.yaw = 0
    g.slice = []
    for k = 0 to 5
        for i = 0 to 63
            g.slice.push(CreateObject("roRegion", g.pic["wall" + k.toStr()], i, 0, 1, 64))
        end for
    end for
    g.near = []
    for i = 0 to 319
        g.near.push(0.0)
    end for
end sub

function Free(g as object, x as integer, y as integer) as boolean
    return g.mz[(y \ 256) * 16 + (x \ 256)] = 0
end function

sub Battle(g as object)
    dx = [1, 0, -1, 0]
    dy = [0, 1, 0, -1]
    if g.turnn > 0 then
        g.turnn = g.turnn - 1
        g.yaw = (g.yaw + 2) and 255
        if g.turnn = 0 then g.dir = (g.dir + 1) and 3
    else
        d = g.dir
        if Free(g, g.px + dx[d] * 150, g.py + dy[d] * 150) then
            g.px = g.px + dx[d] * 14
            g.py = g.py + dy[d] * 14
        else
            g.turnn = 32
        end if
    end if
    ' now and then a robot comes into the way
    if (g.step and 31) = 0 and g.turnn = 0 then
        i = (g.step \ 32) and 15
        d = g.dir
        x = g.px + dx[d] * 256
        y = g.py + dy[d] * 256
        if Free(g, x, y) then
            if Free(g, x + dx[d] * 256, y + dy[d] * 256) then
                x = x + dx[d] * 256
                y = y + dy[d] * 256
            end if
            g.x[i] = x + dy[d] * 60
            g.y[i] = y + dx[d] * 60
        end if
    end if
    for i = 0 to 15
        d = g.vx[i]
        if Free(g, g.x[i] + dx[d] * 100, g.y[i] + dy[d] * 100) then
            g.x[i] = g.x[i] + dx[d] * 4
            g.y[i] = g.y[i] + dy[d] * 4
        else
            g.vx[i] = Rand(g) and 3
        end if
        if ((g.step + i * 5) and 63) = 0 then
            j = 16 + (i + g.step \ 64) mod 16
            g.x[j] = g.x[i]
            g.y[j] = g.y[i]
            g.vx[j] = (g.px - g.x[i]) \ 48
            g.vy[j] = (g.py - g.y[i]) \ 48
            g.life[j] = 60
        end if
    end for
    for j = 16 to 31
        if g.life[j] > 0 then
            g.life[j] = g.life[j] - 1
            x = g.x[j] + g.vx[j]
            y = g.y[j] + g.vy[j]
            if Free(g, x, y) then
                g.x[j] = x
                g.y[j] = y
            else
                g.life[j] = 0
            end if
        end if
    end for
end sub

sub BattleOut(g as object)
    s = g.scr
    s.DrawScaledObject(0, 0, 80, 1, g.pic.sky3)
    s.DrawScaledObject(0, 360, 80, 1, g.pic.floor3)
    px = g.px / 256.0
    py = g.py / 256.0
    co = g.sn[(g.yaw + 64) and 255] / 256.0
    si = g.sn[g.yaw] / 256.0
    mz = g.mz
    slice = g.slice
    near = g.near
    for c = 0 to 319
        k = (c - 159.5) / 200.0
        rx = co - si * k
        ry = si + co * k
        mx = int(px)
        my = int(py)
        if rx > 0 then
            ex = 1 / rx
            tx = (mx + 1 - px) * ex
            ix = 1
        else
            if rx > -0.0001 then rx = -0.0001
            ex = -1 / rx
            tx = (px - mx) * ex
            ix = -1
        end if
        if ry > 0 then
            if ry < 0.0001 then ry = 0.0001
            ey = 1 / ry
            ty = (my + 1 - py) * ey
            iy = 16
        else
            if ry > -0.0001 then ry = -0.0001
            ey = -1 / ry
            ty = (py - my) * ey
            iy = -16
        end if
        m = my * 16 + mx
        w = 0
        while w = 0
            if tx < ty then
                m = m + ix
                w = mz[m]
                d = tx
                tx = tx + ex
                side = 0
            else
                m = m + iy
                w = mz[m]
                d = ty
                ty = ty + ey
                side = 192
            end if
        end while
        if d < 0.05 then d = 0.05
        near[c] = d
        if side = 0 then u = py + d * ry else u = px + d * rx
        u = int((u - int(u)) * 64)
        if u > 63 then u = 63
        h = 620 / d
        s.DrawScaledObject(c * 4, 360 - h / 2, 4, h / 64, slice[(w - 1) * 64 + side + u])
    end for
    ' robots and shots, the far ones first
    o = []
    z = []
    l = []
    for i = 0 to 31
        a = 0.0
        if i < 16 or g.life[i] > 0 then
            x = g.x[i] / 256.0 - px
            y = g.y[i] / 256.0 - py
            a = x * co + y * si
            b = y * co - x * si
        end if
        z.push(a)
        if a > 0.35 then l.push(b * 800 / a) else l.push(9999.0)
        o.push(i)
        j = i
        while j > 0
            if z[o[j - 1]] >= a then exit while
            o[j] = o[j - 1]
            j = j - 1
        end while
        o[j] = i
    end for
    for j = 0 to 31
        i = o[j]
        if l[i] > -700 and l[i] < 700 then
            c = int((l[i] + 640) / 4)
            if c < 0 then c = 0
            if c > 319 then c = 319
            if near[c] > z[i] then
                f = 620 / z[i]
                if i < 16 then
                    f = f * 0.7 / 144
                    s.DrawScaledObject(640 + l[i] - 48 * f, 360 + 310 / z[i] - 144 * f, f, f, g.pic.robot)
                else
                    f = f * 0.22 / 64
                    s.DrawScaledObject(640 + l[i] - 32 * f, 360 - 32 * f, f, f, g.pic.spark)
                end if
            end if
        end if
    end for
end sub

' ---- pages
sub Title(g as object)
    for i = 0 to 1
        Sky(g, "sky0")
        Hills(g, "hill1", 200, 480)
        g.scr.DrawRect(60, 70, 1160, 560, &h00000090)
        Text(g, 100, 110, 1, "ROKU BENCHMARK")
        Text(g, 100, 210, 0, "FOUR SCENES, 42 SECONDS.")
        Text(g, 100, 260, 0, "IT PLAYS BY ITSELF, NOTHING TO PRESS.")
        Text(g, 100, 360, 2, "FLIGHT  120 SHIPS THAT TURN, SMOKE")
        Text(g, 100, 400, 2, "RACE    A ROAD OF 180 LINES, 80 THINGS")
        Text(g, 100, 440, 2, "CROWD   300 PEOPLE, 16 LAMPS")
        Text(g, 100, 480, 2, "BATTLE  A MAZE OF 320 RAYS, ROBOTS")
        Text(g, 100, 570, 0, "VERSION 1")
        g.scr.SwapBuffers()
    end for
    sleep(4000)
end sub

sub Result(g as object)
    n = Hex4(g.a) + Hex4(g.b)
    for i = 0 to 1
        Sky(g, "sky0")
        g.scr.DrawRect(60, 50, 1160, 620, &h00000090)
        Text(g, 100, 80, 1, "ROKU BENCHMARK: RESULT")
        Text(g, 100, 160, 2, "SCENE      REAL FPS     LOWEST")
        for k = 0 to 3
            Text(g, 100, 205 + k * 45, 0, g.names[k])
            t = Tenths(g.fps[k])
            Text(g, 100 + (19 - len(t)) * 24, 205 + k * 45, 0, t)
            t = Tenths(g.low[k])
            Text(g, 100 + (30 - len(t)) * 24, 205 + k * 45, 0, t)
        end for
        Text(g, 100, 390, 0, "60 IS THE MOST.")
        Text(g, 100, 450, 2, "TIME FOR THE SCENES")
        Text(g, 604, 450, 0, Tenths(g.total \ 100) + " S")
        Text(g, 100, 490, 2, "42.0 S IS FULL SPEED.")
        Text(g, 100, 550, 2, "SAME RUN CHECK")
        Text(g, 484, 550, 0, n)
        if n = "CHECKNUM" then Text(g, 724, 550, 3, "RIGHT") else Text(g, 724, 550, 4, "DIFFERENT")
        Text(g, 100, 610, 0, "VERSION 1")
        g.scr.SwapBuffers()
    end for
end sub
