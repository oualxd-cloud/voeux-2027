#!/usr/bin/env python3
"""Bonne année ! À lancer avec :  python3 voeux.py      (q pour quitter)"""
import colorsys, math, os, random, shutil, sys, time, datetime

# ─────────────── À personnaliser ───────────────
TEAM = [
    ("Stanislas", "Santé, grandes victoires et un chiffre d'affaires qui explose !"),
    ("Ahmed",     "Santé, réussite et un compte en banque qui déborde !"),
    ("Abdel",     "Santé, bonheur et des billets plein les poches !"),
]
MESSAGE = [
    "Merci pour cette année passée ensemble.",
    "Je vous souhaite le meilleur, à vous et à vos proches.",
    "Et beaucoup, beaucoup d'argent !",
]
FROM = "Walid"
# ───────────────────────────────────────────────

_today = datetime.date.today()
YEAR = _today.year + 1 if _today.month == 12 else _today.year
FPS = 24
TRUECOLOR = os.environ.get("COLORTERM", "") in ("truecolor", "24bit") or os.name == "nt"

FONT = {
"A":"01110 10001 10001 11111 10001 10001 10001","B":"11110 10001 10001 11110 10001 10001 11110",
"C":"01111 10000 10000 10000 10000 10000 01111","D":"11110 10001 10001 10001 10001 10001 11110",
"E":"11111 10000 10000 11110 10000 10000 11111","F":"11111 10000 10000 11110 10000 10000 10000",
"G":"01111 10000 10000 10011 10001 10001 01111","H":"10001 10001 10001 11111 10001 10001 10001",
"I":"11111 00100 00100 00100 00100 00100 11111","J":"00111 00010 00010 00010 00010 10010 01100",
"K":"10001 10010 10100 11000 10100 10010 10001","L":"10000 10000 10000 10000 10000 10000 11111",
"M":"10001 11011 10101 10101 10001 10001 10001","N":"10001 11001 10101 10101 10011 10001 10001",
"O":"01110 10001 10001 10001 10001 10001 01110","P":"11110 10001 10001 11110 10000 10000 10000",
"Q":"01110 10001 10001 10001 10101 10010 01101","R":"11110 10001 10001 11110 10100 10010 10001",
"S":"01111 10000 10000 01110 00001 00001 11110","T":"11111 00100 00100 00100 00100 00100 00100",
"U":"10001 10001 10001 10001 10001 10001 01110","V":"10001 10001 10001 10001 10001 01010 00100",
"W":"10001 10001 10001 10101 10101 11011 10001","X":"10001 10001 01010 00100 01010 10001 10001",
"Y":"10001 10001 01010 00100 00100 00100 00100","Z":"11111 00001 00010 00100 01000 10000 11111",
"0":"01110 10001 10011 10101 11001 10001 01110","1":"00100 01100 00100 00100 00100 00100 01110",
"2":"01110 10001 00001 00110 01000 10000 11111","3":"11110 00001 00001 01110 00001 00001 11110",
"4":"10010 10010 10010 11111 00010 00010 00010","5":"11111 10000 11110 00001 00001 10001 01110",
"6":"01110 10000 10000 11110 10001 10001 01110","7":"11111 00001 00010 00100 01000 01000 01000",
"8":"01110 10001 10001 01110 10001 10001 01110","9":"01110 10001 10001 01111 00001 00001 01110",
"€":"00111 01000 11110 01000 11110 01000 00111",
" ":"00000 00000 00000 00000 00000 00000 00000",
}

class Quit(Exception):
    pass

# ─────────────── keyboard (q / Esc / Ctrl+C) ───────────────
if os.name == "nt":
    import msvcrt
    def key():
        return msvcrt.getwch() if msvcrt.kbhit() else ""
else:
    import select, termios, tty
    def key():
        if sys.stdin.isatty() and select.select([sys.stdin], [], [], 0)[0]:
            return os.read(sys.stdin.fileno(), 32).decode("utf-8", "ignore")
        return ""

# ─────────────── canvas: each cell holds two square pixels ───────────────
def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)

def colour(c, bg=False):
    r, g, b = c
    lead = 48 if bg else 38
    if TRUECOLOR:
        return f"\x1b[{lead};2;{r};{g};{b}m"
    q = lambda v: 0 if v < 48 else 1 if v < 115 else (v - 35) // 40
    return f"\x1b[{lead};5;{16 + 36 * q(r) + 6 * q(g) + q(b)}m"

BLACK = (0, 0, 0)

class Canvas:
    def __init__(self):
        self.resize()

    def resize(self):
        size = shutil.get_terminal_size((80, 24))
        self.w, self.rows = max(20, size.columns), max(10, size.lines)
        self.h = self.rows * 2
        self.stars = [(random.randrange(self.w), random.randrange(self.h),
                       random.random() * 6.28, random.uniform(.6, 2.2))
                      for _ in range(self.w * self.h // 90)]
        self.clear()

    def clear(self):
        self.px = [[BLACK] * self.w for _ in range(self.h)]
        self.text = {}

    def dot(self, x, y, c, add=False):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            if add:
                o = self.px[y][x]
                c = (o[0] + c[0], o[1] + c[1], o[2] + c[2])
            self.px[y][x] = (clamp(c[0]), clamp(c[1]), clamp(c[2]))

    def write(self, col, row, s, c):
        for i, ch in enumerate(s):
            if 0 <= col + i < self.w and 0 <= row < self.rows:
                self.text[(col + i, row)] = (ch, (clamp(c[0]), clamp(c[1]), clamp(c[2])))

    def centre(self, row, s, c):
        self.write((self.w - len(s)) // 2, row, s, c)

    def fit(self, s, share=.9, tall=.5):
        """Biggest scale at which the block letters still fit."""
        return max(1, min(int(self.w * share) // (len(s) * 6 - 1), int(self.h * tall) // 7))

    def big(self, s, cy, scale, shade, outline=None, amount=1.0):
        """Draw block letters centred on pixel row cy; shade(u, v) gives the colour."""
        s = s.upper()
        wide = (len(s) * 6 - 1) * scale
        x0, y0 = (self.w - wide) // 2, int(cy - 7 * scale / 2)
        lit = []
        for i, ch in enumerate(s):
            for r, bits in enumerate(FONT.get(ch, FONT[" "]).split()):
                for k, b in enumerate(bits):
                    if b == "1":
                        for a in range(scale):
                            for d in range(scale):
                                lit.append((x0 + (i * 6 + k) * scale + a, y0 + r * scale + d))
        if outline:
            for x, y in lit:
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        self.dot(x + ox, y + oy, outline)
        for x, y in lit:
            if amount >= 1 or (x * 7919 + y * 104729) % 1000 < amount * 1000:
                self.dot(x, y, shade((x - x0) / wide, (y - y0) / (7 * scale)))
        return lit

    def sky(self, t, level=1.0):
        for x, y, phase, speed in self.stars:
            v = (45 + 75 * (.5 + .5 * math.sin(phase + t * speed))) * level
            self.dot(x, y, (v * .9, v * .85, v * 1.15))

    def frame(self):
        out = ["\x1b[H"]
        for row in range(self.rows):
            top, bot = self.px[row * 2], self.px[row * 2 + 1]
            fg = bg = None
            if row:
                out.append("\r\n")
            for x in range(self.w):
                a, b = top[x], bot[x]
                t = self.text.get((x, row))
                if t:
                    ch, a = t
                    b = BLACK
                elif a == b:
                    ch, a = " ", fg
                else:
                    ch = "▀"
                if a != fg and a is not None:
                    out.append(colour(a)); fg = a
                if b != bg:
                    out.append(colour(b, True)); bg = b
                out.append(ch)
            out.append("\x1b[0m")
        return "".join(out)

def hsv(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1, s, 1)
    return (r * 255 * v, g * 255 * v, b * 255 * v)

# ─────────────── fireworks ───────────────
class Fireworks:
    def __init__(self):
        self.sparks, self.rockets = [], []

    def launch(self, cv):
        self.rockets.append([random.uniform(.12, .88) * cv.w, cv.h, random.uniform(.12, .42) * cv.h,
                             random.choice((.11, .13, .38, .42, .55, .02))])

    def burst(self, x, y, hue, cv):
        power = min(cv.w, cv.h) * random.uniform(.30, .48)
        for i in range(90):
            a = i / 90 * math.tau
            vx, vy, k = math.cos(a), math.sin(a), random.uniform(.25, 1)
            life = random.uniform(1.1, 1.9)
            self.sparks.append([x, y, vx * power * k, vy * power * k, life, life, hue + random.uniform(-.03, .03)])

    def step(self, cv, dt):
        flying = []
        for r in self.rockets:
            r[1] -= cv.h * .75 * dt
            if r[1] <= r[2]:
                self.burst(r[0], r[1], r[3], cv)
            else:
                flying.append(r)
                for k in range(4):
                    cv.dot(r[0], r[1] + k, (255 - 55 * k, 210 - 50 * k, 150 - 36 * k))
        self.rockets = flying
        alive = []
        drag = math.exp(-1.9 * dt)
        for s in self.sparks:
            s[2] *= drag
            s[3] = s[3] * drag + cv.h * .10 * dt
            s[0] += s[2] * dt; s[1] += s[3] * dt; s[4] -= dt
            if s[4] > 0:
                f = s[4] / s[5]
                cv.dot(s[0], s[1], hsv(s[6], .85 - .5 * max(0, f - .6), min(1, f * 1.4)), add=True)
                alive.append(s)
        self.sparks = alive

# ─────────────── pluie d'argent ───────────────
class Money:
    """Billets et pièces qui tombent, puis s'entassent en bas de l'écran."""
    def __init__(self):
        self.items, self.owed = [], 0.0

    def step(self, cv, t, dt, rate, pile=0.0):
        self.owed += rate * cv.w / 80 * dt
        while self.owed >= 1:
            self.owed -= 1
            self.items.append([random.uniform(0, cv.w), -4.0, random.uniform(.28, .5) * cv.h,
                               random.random() * 6.28, random.uniform(2, 4.5), random.random() < .6])
        floor = cv.h * (1 - pile)
        self.items = [m for m in self.items if m[1] < floor + 2]
        for m in self.items:
            m[1] += m[2] * dt
            x, y, turn = m[0], m[1], math.cos(m[3] + t * m[4])
            if m[5]:                                  # un billet qui tourne sur lui-même
                x += 3 * math.sin(m[3] + t * 1.7)
                half = max(1, round(4 * abs(turn)))
                k = .55 + .4 * abs(turn)
                for ox in range(-half, half + 1):
                    for oy in range(-1, 3):
                        edge = abs(ox) == half or oy in (-1, 2)
                        c = (52, 150, 88) if edge else (225, 245, 200) if abs(ox) <= half // 4 else (110, 205, 135)
                        cv.dot(x + ox, y + oy, tuple(v * k for v in c))
            else:                                     # une pièce qui brille
                k = .6 + .4 * abs(turn)
                for ox, oy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
                    if abs(turn) > .35 or ox == 0:
                        cv.dot(x + ox, y + oy, (255 * k, (205 if ox or oy else 240) * k, (60 if ox or oy else 150) * k))
        if pile:
            for px in range(cv.w):
                bump = .72 + .16 * math.sin(px * .19) + .12 * math.sin(px * .47 + 2)
                for py in range(int(cv.h - cv.h * pile * bump), cv.h):
                    n = (px * 73856093 ^ py * 19349663) % 97
                    glint = 60 * max(0, math.sin(t * 3 + n)) ** 8
                    cv.dot(px, py, (70 + n, 150 + n * .6, 80 + n * .4) if n % 4 == 0 else (185 + n * .5 + glint, 135 + n * .6 + glint, 25 + glint))

def gold(t):
    def shade(u, v):
        k = .5 + .5 * math.sin(u * 6 + v * 1.5 - t * 3.2)
        return (255, 188 + 58 * k, 50 + 140 * k * k)
    return shade

# ─────────────── le spectacle ───────────────
GOLD, SOFT, GREY, GREEN = (255, 205, 80), (245, 240, 225), (150, 150, 145), (130, 225, 150)

def play(cv, seconds, draw):
    start = last = time.monotonic()
    while True:
        now = time.monotonic()
        t = now - start
        if seconds is not None and t >= seconds:
            return
        pressed = key()
        if pressed in ("q", "Q", "\x1b", "\x03"):
            raise Quit
        if shutil.get_terminal_size((80, 24)) != (cv.w, cv.rows):
            before = (cv.w, cv.rows)
            cv.resize()
            if (cv.w, cv.rows) != before:
                sys.stdout.write("\x1b[2J")
        cv.clear()
        draw(t, min(.1, now - last))
        last = now
        sys.stdout.write(cv.frame())
        sys.stdout.flush()
        time.sleep(max(0, 1 / FPS - (time.monotonic() - now)))

def typed(cv, lines, t, speed, row, left=None, pause=.35):
    """Type lines out one letter at a time."""
    for i, (s, c) in enumerate(lines):
        if t <= 0:
            return
        n = int(t * speed)
        col = left if left is not None else (cv.w - len(s)) // 2
        cv.write(col, row + i, s[:n], c)
        if n < len(s):
            cv.write(col + n, row + i, "█", GOLD)
        t -= len(s) / speed + pause

def scene_boot(cv):
    jobs = [("Santé", 1.0, "OK", GREEN), ("Bonheur", 1.0, "OK", GREEN), ("Réussite", 1.0, "OK", GREEN),
            ("Argent", 1.7, "ALERTE : 9 999 % !", GOLD)]
    left, top = max(2, (cv.w - 58) // 2), max(1, cv.rows // 2 - 5)
    command = f"$ sudo bonne-annee --annee {YEAR} --argent illimite"
    def draw(t, dt):
        cv.sky(t, .5)
        typed(cv, [(command, SOFT)], t - .3, 30, top, left)
        clock = t - 2.4
        for i, (label, need, done, c) in enumerate(jobs):
            if clock < 0:
                break
            f = min(1, clock / need)
            n = int(22 * f)
            cv.write(left, top + 2 + i * 2, f"{label:<10}", SOFT)
            cv.write(left + 11, top + 2 + i * 2, "█" * n, c)
            cv.write(left + 11 + n, top + 2 + i * 2, "░" * (22 - n), (70, 75, 70))
            cv.write(left + 35, top + 2 + i * 2, done if f == 1 else f"{int(f * 100)} %", c if f == 1 else GREY)
            clock -= need
    play(cv, 8.8, draw)

def scene_countdown(cv):
    for n in "321":
        def draw(t, dt):
            cv.sky(t)
            glow = max(.15, 1 - t * .75)
            cv.big(n, cv.h / 2, cv.fit(n, .5, .55), lambda u, v: (255 * glow, (215 - 70 * v) * glow, 80 * glow))
        play(cv, 1.0, draw)

def scene_new_year(cv):
    fw, timer, year = Fireworks(), [0.0], str(YEAR)
    for x in (.25, .5, .75):
        fw.burst(cv.w * x, cv.h * .3, random.choice((.11, .38, .02)), cv)
    def draw(t, dt):
        cv.sky(t)
        timer[0] -= dt
        if timer[0] <= 0 and t < 4.6:
            fw.launch(cv); timer[0] = random.uniform(.2, .45)
        fw.step(cv, dt)
        size = cv.fit(year, .6, .34)
        cv.big(year, cv.h * .52, size, gold(t), BLACK)
        cv.centre(int(cv.rows * .52) + size * 7 // 4 + 3, "B O N N E   A N N É E   !", SOFT)
    play(cv, 6.2, draw)

def scene_names(cv):
    money = Money()
    for name, wish in TEAM:
        def draw(t, dt):
            cv.sky(t, .6)
            money.step(cv, t, dt, 9)
            size = cv.fit(name, .82, .32)
            cv.big(name, cv.h * .44, size, gold(t), BLACK, min(1, t / .6))
            row = int(cv.rows * .44) + size * 7 // 4 + 3
            if t > .7:
                shown = wish[:int((t - .7) * 38)]
                cv.write((cv.w - len(wish)) // 2, row, shown, SOFT)
        play(cv, 5.0, draw)

def scene_jackpot(cv):
    money = Money()
    lines = [(s, SOFT) for s in MESSAGE[:-1]] + [(MESSAGE[-1], GOLD), ("", SOFT), (FROM, GREEN)]
    names = ", ".join(n for n, _ in TEAM[:-1]) + " et " + TEAM[-1][0]
    def draw(t, dt):
        cv.sky(t, .6)
        money.step(cv, t, dt, 7, .22 * min(1, t / 9))
        f = min(1, t / 4)
        amount = f"{int(1_000_000 * (1 - (1 - f) ** 3)):,}".replace(",", " ") + " €"
        size = cv.fit("1 000 000 €", .9, .3)
        cy = cv.h * .25
        cv.centre(max(0, int(cy / 2) - size * 7 // 4 - 3), f"Solde {YEAR} de {names}", SOFT)
        cv.big(amount, cy, size, gold(t), BLACK)
        typed(cv, lines, t - 4.3, 30, int(cy / 2) + size * 7 // 4 + 3, None, .4)
        if t > 14:
            cv.write(cv.w - 12, 0, "q : quitter", (95, 95, 88))
    play(cv, None, draw)

def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not sys.stdout.isatty():
        sys.exit("Ouvrez un terminal pour voir l'animation : python3 voeux.py")
    old = None
    if os.name == "nt":
        os.system("")                 # switches on colours in Windows consoles
    elif sys.stdin.isatty():
        old = termios.tcgetattr(sys.stdin)
        tty.setcbreak(sys.stdin)
    sys.stdout.write("\x1b[?1049h\x1b[?25l\x1b[?7l\x1b[2J")
    try:
        cv = Canvas()
        for scene in (scene_boot, scene_countdown, scene_new_year, scene_names, scene_jackpot):
            scene(cv)
    except (Quit, KeyboardInterrupt):
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?7h\x1b[?25h\x1b[?1049l")
        sys.stdout.flush()
        if old:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)
    print(f"\x1b[38;5;220mBonne année {YEAR} à " + ", ".join(n for n, _ in TEAM[:-1]) + f" et {TEAM[-1][0]} !\x1b[0m")

if __name__ == "__main__":
    main()
