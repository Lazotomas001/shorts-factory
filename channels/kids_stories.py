"""Three extra kids formats, modeled on what the most-viewed kids Shorts do well (all original):

* jungle  - "Who's hiding in the jungle?": hear an animal sound, guess, the animal pops out of a bush.
            (big, bright animal reveals + animal sounds, like jungle sing-along hits)
* copyme  - "Copy Me!": two characters, nearly wordless physical comedy. One does a move, the other copies,
            and the last copy goes comically wrong. (universal, language-free slapstick, like imitation-game hits)
* sharing - "<Friend> shares snacks with farm animals": a hungry animal arrives, kids guess its favorite food,
            it gets fed and says thank you. (kindness + animals + food, like baby-feeds-animals hits)

Each builder returns (timeline, frame_fn, title, key, tags, description_line).
"""
import math

from PIL import Image, ImageDraw

from factory import audio
from factory.render import W, H, vgradient, text_block, ease_out_back, clamp01, fit_size
from factory.timeline import Timeline
from channels.cartoon_art import CHARACTERS, PALETTE, blob, shade
from channels.animal_art import ANIMALS, FARM, JUNGLE, FOOD_NAMES, draw_animal, draw_food, heart

FONT = "ComicNeue-Bold.otf"
ANIMAL_VOICE = dict(pitch="+25Hz", rate="+5%")


def _pick(rng, ledger, channel, pool, n):
    """Prefer animals that weren't in the last few videos of this format."""
    recent = set()
    for k in ledger.recent(channel, 6):
        recent.update(k.split("-")[1:])
    fresh = [a for a in pool if a not in recent]
    order = list(rng.permutation(fresh)) + list(rng.permutation([a for a in pool if a in recent]))
    return [str(a) for a in order[:n]]


def _banner(d, text, color, p):
    d.rounded_rectangle([90, 240, 990, 430], radius=50, fill=(255, 255, 255), outline=color, width=10)
    size = fit_size(d, text, FONT, 110, 820)
    text_block(d, text, W / 2, 335, FONT, int(size * max(p, 0.2)), fill=shade(color, 0.7), stroke=(255, 255, 255), sw=2, max_w=880)


def _confetti(rng, n=90):
    cols = list(PALETTE.values())
    return [(rng.uniform(0, W), rng.uniform(-400, 0), rng.uniform(250, 550), rng.uniform(0, 6), cols[i % len(cols)]) for i in range(n)]


def _draw_confetti(d, parts, age):
    for x, y0, v, ph, c in parts:
        y = y0 + v * age
        if 0 < y < H:
            xx = x + math.sin(age * 3 + ph) * 30
            d.rectangle([xx - 10, y - 6, xx + 10, y + 6], fill=c)


def _star(d, cx, cy, r, color=(255, 220, 60)):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = math.radians(-90 + i * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color, outline=(120, 90, 20))


def _seg_p(tl, t, seg, dur=None):
    dur = dur or max(0.01, seg["end"] - seg["start"])
    return clamp01((t - seg["start"]) / dur)


# =================================================================== JUNGLE
def _jungle_bg(rng):
    img = vgradient((30, 120, 70), (170, 225, 140))
    d = ImageDraw.Draw(img)
    for i in range(7):  # far trees
        x = rng.uniform(-50, W + 50)
        d.rectangle([x - 25, 700, x + 25, 1500], fill=(70, 110, 60))
        for k in range(4):
            _e(d, x + rng.uniform(-140, 140), 650 + rng.uniform(-120, 80), rng.uniform(110, 170), rng.uniform(80, 120), (40, 130, 70))
    d.rectangle([0, 1480, W, H], fill=(95, 165, 70))
    for x in range(0, W, 40):  # grass tufts
        d.polygon([(x, 1490), (x + 20, 1440 + (x * 7) % 30), (x + 40, 1490)], fill=(80, 150, 60))
    for sx, x0 in ((1, -40), (-1, W + 40)):  # big foreground leaves
        for k in range(3):
            ang = math.radians(-60 + k * 25) if sx > 0 else math.radians(-120 - k * 25)
            ln = 420 - k * 60
            tip = (x0 + math.cos(ang) * ln, 1750 + math.sin(ang) * ln)
            mid = ((x0 + tip[0]) / 2, (1750 + tip[1]) / 2)
            nx, ny = -math.sin(ang) * 80, math.cos(ang) * 80
            d.polygon([(x0, 1750), (mid[0] + nx, mid[1] + ny), tip, (mid[0] - nx, mid[1] - ny)], fill=(50, 150, 60), outline=(30, 90, 40))
            d.line([(x0, 1750), tip], fill=(30, 100, 40), width=6)
    return img


def _e(d, cx, cy, rx, ry, fill, outline=None, width=0):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, outline=outline, width=width)


def _vines(d, t):
    for i, x in enumerate((140, 380, 720, 960)):
        sway = math.sin(t * 1.3 + i) * 25
        pts = [(x + sway * (k / 10) ** 2, k * 55) for k in range(11)]
        d.line(pts, fill=(60, 120, 40), width=10)
        for k in range(2, 11, 2):
            px, py = pts[k]
            _e(d, px + (18 if k % 4 else -18), py, 26, 14, (80, 170, 60), (40, 100, 40), 3)


def _bush(d, cx, cy, shake, t):
    dx = math.sin(t * 45) * shake
    for ox, oy, r in ((-230, 60, 150), (230, 60, 150), (-120, -40, 170), (120, -40, 170), (0, -110, 180), (0, 60, 200)):
        _e(d, cx + ox + dx * (1 + oy / 300), cy + oy, r, r * 0.85, (55, 150, 65), (35, 100, 45), 6)
    for ox, oy in ((-150, -60), (90, -150), (180, 40), (-40, 80), (-260, 80), (40, -20)):
        _e(d, cx + ox + dx, cy + oy, 24, 14, (90, 190, 80))


def build_jungle(rng, ledger, channel, char, voice):
    tl = Timeline(voice=voice, rate="-8%")
    animals = _pick(rng, ledger, channel + ":jungle", JUNGLE, 4)
    tl.say(rng.choice([f"Who lives in the jungle? Let's find out with {char}!",
                       f"Shh! {char} hears something in the jungle. Who's hiding?",
                       f"Jungle peekaboo with {char}! Listen and guess!"]), "intro", title="Who's in the jungle?")
    for k, a in enumerate(animals):
        info = ANIMALS[a]
        tl.fx(audio.rustle(rng), gain=0.9)
        tl.say(rng.choice(["Rustle, rustle! Who's in the bush?", "Listen! Who's hiding?", "Peekaboo! Who could it be?",
                           "Shh... who is in there?"]), "ask", gap=0.15, r=k)
        tl.say(info["sound"], "hint", gap=0.2, r=k, **ANIMAL_VOICE)
        for j in range(3):
            tl.fx(audio.tick(), gain=0.7)
            tl.hold(0.6, "count3", r=k, num=3 - j)
        tl.fx(audio.pop(), gain=0.7)
        tl.fx(audio.slide_whistle(True, 0.35), gain=0.35)
        tl.say(rng.choice([f"It's a {info['name']}!", f"Peekaboo! A {info['name']}!", f"Hello, {info['name']}!"]),
               "reveal", gap=0.1, r=k)
        tl.say(f"The {info['name']} says: {info['sound']}", "sound", gap=0.4, r=k)
    tl.fx(audio.fanfare(), gain=0.5)
    tl.say(rng.choice(["Hooray! You found all the jungle friends!", "Great guessing! Bye bye, jungle friends!",
                       "Wow, you know your animal sounds! See you soon!"]), "finale", r=len(animals) - 1)

    bg = _jungle_bg(rng)
    cinfo = CHARACTERS[char]
    confetti = _confetti(rng)
    finale_t = next(s["start"] for s in tl.segments if s["kind"] == "finale")
    reveal_t = {s["r"]: s["start"] for s in tl.segments if s["kind"] == "reveal"}
    BX, BY = 560, 1080

    def frame(t):
        img = bg.copy()
        d = ImageDraw.Draw(img)
        _vines(d, t)
        seg = tl.at(t) or tl.segments[0]
        kind, r = seg["kind"], seg.get("r")
        jump = 0.0
        if t >= finale_t:
            for i, a in enumerate(animals):
                hop = abs(math.sin(t * 4 + i)) * 60
                draw_animal(d, a, 150 + i * 260, 930 - hop, 120, t, mouth=abs(math.sin(t * 6 + i)) * 0.6, happy=True)
            _bush(d, BX, BY + 80, 0, t)
            _draw_confetti(d, confetti, t - finale_t)
            jump = 0.35 * abs(math.sin((t - finale_t) * 5))
        else:
            revealed = kind in ("reveal", "sound")
            if revealed:
                p = ease_out_back(clamp01((t - reveal_t[r]) / 0.5))
                a = animals[r]
                _bush(d, BX, BY, 0, t)
                talking = kind == "sound" and tl.talking(t)
                draw_animal(d, a, BX + 20, BY - 60 - 260 * p, 250 * max(p, 0.05), t,
                            mouth=abs(math.sin(t * 14)) if talking else 0, happy=not talking)
                text_block(d, ANIMALS[a]["name"].upper() + "!", W / 2, 330, FONT, 160,
                           fill=(255, 240, 120), stroke=(60, 40, 30), sw=14)
            elif r is not None:
                shake = 28 if kind in ("ask", "hint") else 10
                _bush(d, BX, BY, shake, t)
                if kind in ("hint", "count3"):  # glinting eyes in the bush
                    if (t % 2.2) > 0.15:
                        for sx in (-1, 1):
                            _e(d, BX + sx * 45, BY - 40, 26, 32, (255, 255, 255), (20, 20, 20), 4)
                            _e(d, BX + sx * 45 + 5, BY - 34, 12, 16, (20, 20, 20))
                label = "?" if kind != "count3" else str(seg["num"])
                text_block(d, label, W / 2, 330, FONT, 200, fill=(255, 255, 255), stroke=(30, 80, 40), sw=12)
            else:
                _bush(d, BX, BY, 0, t)
        if kind == "intro":
            _banner(d, seg["title"], cinfo["color"], ease_out_back(_seg_p(tl, t, seg, 0.6)))
        if kind == "reveal":
            jump = 0.3 * abs(math.sin((t - seg["start"]) * 5))
        blob(d, 200, 1400, 130, cinfo["color"], t, talking=tl.talking(t) and kind not in ("hint", "sound"),
             jump=jump, extra=cinfo["extra"])
        return img

    names = [ANIMALS[a]["name"] for a in animals]
    title = (f"Who's Hiding in the Jungle? {ANIMALS[animals[0]]['emoji']} Animal Sounds for Kids | "
             + ", ".join(n.title() for n in names))
    tags = ["animal sounds", "jungle animals", "guess the animal", "peekaboo", *names]
    return tl, frame, title, "jungle-" + "-".join(animals), tags, \
        "Listen to the animal sound, guess who's hiding in the bush, then say it together!"


# =================================================================== COPY ME
MOVES = {  # word, sound effect
    "jump": ("Jump!", lambda rng: audio.boing()),
    "spin": ("Spin!", lambda rng: audio.whoosh(rng, 0.6)),
    "stretch": ("Stretch up tall!", lambda rng: audio.slide_whistle(True, 0.7)),
    "squish": ("Squish down!", lambda rng: audio.slide_whistle(False, 0.6)),
    "wiggle": ("Wiggle wiggle!", lambda rng: audio.boing()),
    "tiny": ("Get tiny!", lambda rng: audio.slide_whistle(False, 0.7)),
    "big": ("Get big!", lambda rng: audio.slide_whistle(True, 0.7)),
}
FAILS = ["dizzy", "rocket", "boingy"]


def _move_pose(move, p):
    """-> (dy, sx, sy, rot_degrees) for a move at progress p (0..1)."""
    b = math.sin(math.pi * clamp01(p))
    if move == "jump":
        return -b * 320, 1 - 0.1 * b, 1 + 0.1 * b, 0
    if move == "spin":
        e = 0.5 - 0.5 * math.cos(math.pi * clamp01(p))
        return -b * 60, 1, 1, 360 * e
    if move == "stretch":
        return 0, 1 - 0.25 * b, 1 + 0.6 * b, 0
    if move == "squish":
        return 0, 1 + 0.4 * b, 1 - 0.45 * b, 0
    if move == "wiggle":
        return 0, 1, 1, 22 * math.sin(p * 8 * math.pi) * b
    if move == "tiny":
        k = 1 - 0.55 * b
        return 0, k, k, 0
    if move == "big":
        k = 1 + 0.4 * b
        return 0, k, k, 0
    return 0, 1, 1, 0


def _fail_pose(fail, p, t):
    """Comedy ending for the copier. p runs 0..1 over the whole fail segment."""
    if fail == "dizzy":     # spins way too much, wobbles, falls over
        if p < 0.45:
            e = p / 0.45
            return -math.sin(math.pi * e) * 80, 1, 1, 360 * 3 * e * e
        if p < 0.7:
            return 0, 1, 1, 15 * math.sin(t * 14)
        e = clamp01((p - 0.7) / 0.08)
        return 0, 1, 1, -90 * e
    if fail == "rocket":    # jumps so high it leaves the screen, lands flat
        if p < 0.3:
            e = p / 0.3
            return -2200 * e * e, 1 - 0.1 * e, 1 + 0.2 * e, 0
        if p < 0.55:
            return -2200, 1, 1, 0
        if p < 0.7:
            e = (p - 0.55) / 0.15
            return -2200 * (1 - e * e), 1, 1.2, 0
        e = clamp01((p - 0.7) / 0.3)
        k = 1 - math.exp(-e * 4) * math.cos(e * 18)  # flat, then wobbles back
        return 0, 1.6 - 0.6 * k, 0.35 + 0.65 * k, 0
    # boingy: stretches way too tall, snaps back and wobbles like jelly
    if p < 0.4:
        e = p / 0.4
        return 0, 1 - 0.4 * e, 1 + 1.6 * e, 0
    e = (p - 0.4) / 0.6
    w = math.exp(-e * 3) * math.sin(e * 30)
    return 0, 1 + 0.4 * w, 1 - 0.5 * w, 0


class Sprite:
    """A character pre-drawn on its own layer so it can be squashed, stretched and rotated."""

    def __init__(self, name, r=150):
        self.name, self.info, self.r = name, CHARACTERS[name], r
        self.w, self.h = int(2.8 * r), int(3.4 * r)

    def paste(self, img, x, ground, t, dy=0, sx=1, sy=1, rot=0, talking=False, jump=0.0):
        r = self.r
        layer = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        blob(ImageDraw.Draw(layer), self.w / 2, self.h / 2, r, self.info["color"], t, talking=talking,
             jump=jump, extra=self.info["extra"])
        if sx != 1 or sy != 1:
            layer = layer.resize((max(2, int(self.w * sx)), max(2, int(self.h * sy))), Image.BILINEAR)
        if rot:
            layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
        lw, lh = layer.size
        if abs(rot) > 60:                          # lying down
            cy = ground - r * 0.85 * sx + dy
        else:
            cy = ground - r * 1.08 * sy + dy
        img.paste(layer, (int(x - lw / 2), int(cy - lh / 2)), layer)


def _playroom_bg(rng):
    top, bot = [((255, 225, 240), (255, 245, 225)), ((215, 240, 255), (245, 250, 255)),
                ((235, 225, 255), (255, 245, 235))][int(rng.integers(0, 3))]
    img = vgradient(top, bot)
    d = ImageDraw.Draw(img)
    cols = list(PALETTE.values())
    for i in range(28):
        x, y = rng.uniform(0, W), rng.uniform(150, 1250)
        c = cols[int(rng.integers(0, len(cols)))]
        _e(d, x, y, 18, 18, tuple(int(v * 0.35 + 255 * 0.65) for v in c))
    floor = [(255, 200, 120), (255, 225, 160)] if rng.random() < 0.5 else [(170, 215, 255), (205, 232, 255)]
    for i in range(12):
        for j in range(8):
            d.rectangle([i * 100, 1320 + j * 100, i * 100 + 100, 1420 + j * 100], fill=floor[(i + j) % 2])
    d.rectangle([0, 1300, W, 1325], fill=(200, 140, 100))
    return img


def build_copyme(rng, ledger, channel, char, voice):
    names = [char] + [n for n in rng.permutation(list(CHARACTERS)) if n != char][:1]
    leader, copier = Sprite(str(names[0]), 185), Sprite(str(names[1]), 185)
    tl = Timeline(voice=voice, rate="-5%")
    moves = [str(m) for m in rng.permutation(list(MOVES))[:4]]
    fail = str(rng.choice(FAILS))
    fail_move = {"dizzy": "spin", "rocket": "jump", "boingy": "stretch"}[fail]
    tl.say(rng.choice([f"Copy me! Copy me! Ready, {copier.name}?", f"Let's play Copy Me! Ready, {copier.name}?",
                       f"{leader.name} and {copier.name} play Copy Me!"]), "intro", gap=0.3, title="Copy Me!")
    for k, m in enumerate(moves):
        word, sfx = MOVES[m]
        tl.say(word, "call", gap=0.05, move=m, k=k)
        tl.fx(sfx(rng), gain=0.6)
        tl.hold(1.0, "lead", move=m, k=k)
        tl.hold(0.35, "wait", move=m, k=k)
        tl.fx(sfx(rng), gain=0.6)
        tl.hold(1.0, "copy", move=m, k=k)
        tl.fx(audio.twinkle(), gain=0.35)
        tl.hold(0.45, "good", move=m, k=k)
    # the comedy finish
    word, sfx = MOVES[fail_move]
    tl.say(rng.choice(["One more! " + word, "Last one! " + word]), "call", gap=0.05, move=fail_move, k=len(moves))
    tl.fx(sfx(rng), gain=0.6)
    tl.hold(1.0, "lead", move=fail_move, k=len(moves))
    tl.hold(0.3, "wait", move=fail_move, k=len(moves))
    fs = tl.t
    if fail == "dizzy":
        tl.fx(audio.whoosh(rng, 1.2), gain=0.7)
        tl.fx(audio.slide_whistle(False, 0.5), at=fs + 1.6, gain=0.5)
        tl.fx(audio.bonk(), at=fs + 2.75, gain=0.9)
    elif fail == "rocket":
        tl.fx(audio.slide_whistle(True, 0.9), gain=0.6)
        tl.fx(audio.slide_whistle(False, 0.6), at=fs + 2.2, gain=0.6)
        tl.fx(audio.bonk(), at=fs + 2.8, gain=0.9)
        tl.fx(audio.boing(), at=fs + 3.0, gain=0.6)
    else:
        tl.fx(audio.slide_whistle(True, 1.6), gain=0.6)
        tl.fx(audio.boing(), at=fs + 1.6, gain=0.8)
        tl.fx(audio.boing(), at=fs + 2.1, gain=0.5)
    tl.hold(4.0, "fail", fail=fail)
    tl.say(rng.choice([f"Ha ha ha! Silly {copier.name}!", f"Oopsie! Ha ha! Silly {copier.name}!"]), "laugh", gap=0.3, fail=fail)
    tl.fx(audio.fanfare(), gain=0.5)
    tl.say(rng.choice(["Now you try! Can you copy me? Bye bye!", "Your turn! Jump and spin with us! Bye bye!",
                       "Can you copy too? See you next time!"]), "finale", fail=fail)

    bg = _playroom_bg(rng)
    confetti = _confetti(rng)
    finale_t = next(s["start"] for s in tl.segments if s["kind"] == "finale")
    fail_seg = next(s for s in tl.segments if s["kind"] == "fail")
    LX, CX, G = 290, 790, 1360

    def frame(t):
        img = bg.copy()
        d = ImageDraw.Draw(img)
        seg = tl.at(t) or tl.segments[0]
        kind = seg["kind"]
        lpose, cpose = (0, 1, 1, 0), (0, 1, 1, 0)
        m = seg.get("move")
        if kind == "lead":
            lpose = _move_pose(m, _seg_p(tl, t, seg))
        elif kind == "copy":
            cpose = _move_pose(m, _seg_p(tl, t, seg))
        if t >= fail_seg["start"]:
            p = clamp01((t - fail_seg["start"]) / (fail_seg["end"] - fail_seg["start"]))
            cpose = _fail_pose(fail, p, t)
            if t >= fail_seg["end"]:  # stays in the end pose (lying down / recovered)
                cpose = _fail_pose(fail, 1.0, t)
        ljump = 0
        if kind in ("laugh", "finale"):
            ljump = 0.25 * abs(math.sin(t * 7))
        # shadows
        for x, pose in ((LX, lpose), (CX, cpose)):
            lift = clamp01(-pose[0] / 600)
            w = 120 * (1 - 0.5 * lift) * pose[1]
            if lift < 1:
                _e(d, x, G + 8, w, 22 * (1 - 0.5 * lift), (190, 170, 160))
        leader.paste(img, LX, G, t, *lpose, talking=tl.talking(t), jump=ljump)
        copier.paste(img, CX, G, t, *cpose, jump=0.25 * abs(math.sin(t * 7)) if kind == "good" else 0)
        if fail == "dizzy" and fail_seg["start"] + 1.5 < t:
            for i in range(3):
                a = t * 4 + i * 2.1
                head_x = CX - 150 if t > fail_seg["start"] + 2.8 else CX
                head_y = G - 140 if t > fail_seg["start"] + 2.8 else G - 480
                _star(d, head_x + math.cos(a) * 90, head_y + math.sin(a) * 25, 26)
        if kind in ("call", "lead", "wait", "copy"):
            word = MOVES[m][0].upper()
            p = ease_out_back(clamp01((t - seg["start"]) / 0.35)) if kind == "call" else 1
            size = fit_size(d, word, FONT, 150, 900)
            text_block(d, word, W / 2, 360, FONT, int(size * max(p, 0.2)), fill=(255, 255, 255),
                       stroke=shade(leader.info["color"], 0.5), sw=14)
            arrow_x = LX if kind in ("call", "lead") else CX
            ay = 560 + math.sin(t * 8) * 12
            d.polygon([(arrow_x - 40, ay), (arrow_x + 40, ay), (arrow_x, ay + 60)], fill=(255, 90, 90), outline=(120, 30, 30))
        if kind == "good":
            text_block(d, "Good copy!", W / 2, 360, FONT, 120, fill=(255, 235, 90), stroke=(90, 60, 20), sw=12)
        if kind == "laugh":
            text_block(d, "HA HA HA!", W / 2, 360, FONT, 170, fill=(255, 140, 180), stroke=(90, 30, 60), sw=14)
        if kind == "intro":
            _banner(d, seg["title"], leader.info["color"], ease_out_back(_seg_p(tl, t, seg, 0.6)))
        if t >= finale_t:
            _draw_confetti(d, confetti, t - finale_t)
            text_block(d, "Your turn!", W / 2, 360, FONT, 150, fill=(255, 255, 255), stroke=(60, 60, 120), sw=14)
        return img

    emoji = {"dizzy": "😵", "rocket": "🚀", "boingy": "🤪"}[fail]
    title = f"Copy Me! {emoji} {leader.name} & {copier.name} Silly Copy Game | Funny Cartoon for Kids"
    tags = ["copy me", "imitation game", "funny cartoon", "kids comedy", "toddler games", "follow the leader",
            leader.name, copier.name]
    return tl, frame, title, "copyme-" + "-".join(moves) + "-" + fail, tags, \
        "Jump, spin, wiggle and stretch along! Can you copy every move?"


# =================================================================== SHARING
def _farm_bg(rng):
    img = vgradient((120, 200, 255), (220, 245, 255))
    d = ImageDraw.Draw(img)
    d.polygon([(x, 1150 + 40 * math.sin(x * 0.005)) for x in range(0, W + 20, 20)] + [(W, H), (0, H)], fill=(130, 205, 100))
    # barn
    bx, by = 70, 760
    d.rectangle([bx, by + 160, bx + 330, by + 460], fill=(200, 60, 50), outline=(110, 30, 30), width=6)
    d.polygon([(bx - 25, by + 170), (bx + 355, by + 170), (bx + 165, by)], fill=(170, 45, 40), outline=(110, 30, 30))
    d.rectangle([bx + 110, by + 300, bx + 220, by + 460], fill=(250, 240, 230), outline=(110, 30, 30), width=5)
    d.line([bx + 110, by + 300, bx + 220, by + 460], fill=(200, 60, 50), width=8)
    d.line([bx + 220, by + 300, bx + 110, by + 460], fill=(200, 60, 50), width=8)
    _e(d, bx + 165, by + 100, 32, 32, (250, 240, 230), (110, 30, 30), 5)
    # fence
    for x in range(430, W + 40, 90):
        d.rectangle([x, 1120, x + 26, 1250], fill=(250, 245, 235), outline=(150, 120, 100), width=3)
    for y in (1150, 1205):
        d.rectangle([420, y, W, y + 20], fill=(250, 245, 235), outline=(150, 120, 100), width=3)
    d.rectangle([0, 1400, W, H], fill=(110, 185, 85))
    for i in range(40):
        x, y = rng.uniform(0, W), rng.uniform(1300, 1850)
        c = [(255, 255, 255), (255, 220, 60), (255, 150, 190)][i % 3]
        for a in range(5):
            _e(d, x + math.cos(a * 1.26) * 9, y + math.sin(a * 1.26) * 9, 7, 7, c)
        _e(d, x, y, 6, 6, (255, 200, 50))
    return img


def _basket(d, cx, cy, foods):
    for i, f in enumerate(foods):
        draw_food(d, f, cx - 60 + i * 40, cy - 55 - (i % 2) * 15, 38)
    d.rounded_rectangle([cx - 115, cy - 50, cx + 115, cy + 70], radius=30, fill=(200, 140, 70), outline=(110, 70, 30), width=6)
    for k in range(-2, 3):
        d.line([cx + k * 45, cy - 45, cx + k * 45, cy + 65], fill=(160, 100, 45), width=5)
    d.line([cx - 110, cy + 10, cx + 110, cy + 10], fill=(160, 100, 45), width=5)
    d.arc([cx - 100, cy - 170, cx + 100, cy + 40], 190, 350, fill=(110, 70, 30), width=10)


def _bubble(d, cx, cy, content):
    _e(d, cx, cy, 120, 100, (255, 255, 255), (120, 120, 150), 6)
    _e(d, cx - 95, cy + 120, 22, 18, (255, 255, 255), (120, 120, 150), 4)
    _e(d, cx - 125, cy + 165, 13, 11, (255, 255, 255), (120, 120, 150), 3)
    content(cx, cy)


def build_sharing(rng, ledger, channel, char, voice):
    tl = Timeline(voice=voice, rate="-8%")
    pool = FARM[:]
    animals = []
    for a in _pick(rng, ledger, channel + ":share", pool, len(pool)):  # avoid two animals with the same food
        if ANIMALS[a]["food"] not in [ANIMALS[x]["food"] for x in animals]:
            animals.append(a)
        if len(animals) == 4:
            break
    foods = [ANIMALS[a]["food"] for a in animals]
    tl.say(rng.choice([f"{char} has a basket full of snacks! Let's share with our farm friends!",
                       f"Hi! It's {char}! Who's hungry on the farm today?",
                       f"Snack time on the farm! {char} loves to share!"]), "intro", title="Snack time on the farm!")
    for k, a in enumerate(animals):
        info = ANIMALS[a]
        food = FOOD_NAMES[info["food"]]
        tl.fx(audio.boing(), gain=0.3)
        tl.say(rng.choice([f"Look! A hungry {info['name']}!", f"Here comes a {info['name']}!", f"Who's this? A {info['name']}!"]),
               "arrive", gap=0.1, r=k)
        tl.say(info["sound"], "asound", gap=0.25, r=k, **ANIMAL_VOICE)
        tl.say(rng.choice([f"What does the {info['name']} like to eat?", f"What snack is for the {info['name']}?"]),
               "ask", gap=0.1, r=k)
        for j in range(3):
            tl.fx(audio.tick(), gain=0.7)
            tl.hold(0.6, "count3", r=k, num=3 - j)
        tl.fx(audio.ding(), gain=0.5)
        tl.say(rng.choice([f"{food[0].upper() + food[1:]}! Here you go!", f"{food[0].upper() + food[1:]}! Sharing is caring!"]),
               "give", gap=0.1, r=k)
        tl.fx(audio.munch(rng), gain=0.8)
        tl.hold(0.9, "munch", r=k)
        tl.fx(audio.twinkle(), gain=0.35)
        tl.say(rng.choice(["Yum yum! Thank you!", "Mmm, yummy! Thank you!", "Thank you, friend!"]), "thanks", gap=0.3,
               r=k, **ANIMAL_VOICE)
    tl.fx(audio.fanfare(), gain=0.5)
    tl.say(rng.choice([f"Everyone is happy! Sharing is caring! Bye bye!",
                       f"Yay! {char} shared with every friend! See you next time!"]), "finale", r=len(animals) - 1)

    bg = _farm_bg(rng)
    cinfo = CHARACTERS[char]
    confetti = _confetti(rng)
    finale_t = next(s["start"] for s in tl.segments if s["kind"] == "finale")
    first = {}
    for s in tl.segments:
        if "r" in s:
            first.setdefault((s["r"], s["kind"]), s)
    CX, CY, AX, AY, BKX, BKY = 210, 1500, 760, 1180, 420, 1560
    hearts = [(rng.uniform(-120, 120), rng.uniform(0, 1), rng.uniform(0.6, 1.2)) for _ in range(8)]

    def frame(t):
        img = bg.copy()
        d = ImageDraw.Draw(img)
        seg = tl.at(t) or tl.segments[0]
        kind, r = seg["kind"], seg.get("r")
        jump = 0
        if t >= finale_t:
            for i, a in enumerate(animals):
                hop = abs(math.sin(t * 4 + i)) * 50
                draw_animal(d, a, 330 + i * 210 + (i % 2) * 0, 1060 + (i % 2) * 170 - hop, 130, t, happy=True)
            for i in range(10):
                y = 1000 - ((t - finale_t) * 160 + i * 90) % 700
                heart(d, 150 + i * 90, y, 22)
            _draw_confetti(d, confetti, t - finale_t)
            jump = 0.3 * abs(math.sin((t - finale_t) * 5))
        elif r is not None:
            a = animals[r]
            arrive = first[(r, "arrive")]["start"]
            p = clamp01((t - arrive) / 0.9)
            x = AX + (1 - (1 - (1 - p) ** 3)) * 600
            hop = abs(math.sin((t - arrive) * 10)) * 40 * (1 - p)
            eating = kind == "munch"
            talking = kind in ("asound", "thanks") and tl.talking(t)
            happy = kind in ("munch", "thanks")
            mouth = abs(math.sin(t * 16)) if (eating or talking) else 0
            draw_animal(d, a, x, AY - hop, 230, t, mouth=mouth, happy=happy and not talking, look=-1)
            food = ANIMALS[a]["food"]
            if kind in ("ask", "count3"):
                num = "?" if kind == "ask" else str(seg["num"])
                _bubble(d, AX + 150, 720, lambda bx, by: text_block(d, num, bx, by, FONT, 130, fill=(90, 90, 140), stroke=(255, 255, 255), sw=4))
            if kind == "give":
                q = clamp01((t - seg["start"]) / 0.8)
                fx = BKX + (AX - BKX) * q
                fy = BKY - 150 + (AY - 80 - (BKY - 150)) * q - math.sin(math.pi * q) * 350
                draw_food(d, food, fx, fy, 70 + 20 * q)
                text_block(d, FOOD_NAMES[food].split(" ", 1)[-1].upper() + "!", W / 2, 360, FONT, 150,
                           fill=(255, 240, 120), stroke=(90, 60, 30), sw=14)
            if kind == "munch":
                draw_food(d, food, AX - 30, AY - 70, 60 * (1 - _seg_p(tl, t, seg)))
            if kind in ("munch", "thanks"):
                age = t - first[(r, "munch")]["start"]
                for hx, ph, sp in hearts:
                    y = AY - 250 - ((age * 150 * sp + ph * 300) % 400)
                    heart(d, AX + hx, y, 20)
            if kind in ("arrive", "asound"):
                text_block(d, ANIMALS[a]["name"].upper(), W / 2, 360, FONT, 150, fill=(255, 255, 255),
                           stroke=(90, 60, 30), sw=14)
            if kind == "give":
                jump = 0.25 * abs(math.sin((t - seg["start"]) * 6))
        remaining = foods[(r + 1 if r is not None and kind not in ("arrive", "asound", "ask", "count3") else (r or 0)):]
        if t < finale_t:
            _basket(d, BKX, BKY, remaining)
        if kind == "intro":
            _banner(d, seg["title"], cinfo["color"], ease_out_back(_seg_p(tl, t, seg, 0.6)))
        blob(d, CX, CY, 130, cinfo["color"], t, talking=tl.talking(t) and kind not in ("asound", "thanks"),
             jump=jump, extra=cinfo["extra"])
        return img

    names = [ANIMALS[a]["name"] for a in animals]
    title = (f"{char} Shares Snacks with Farm Animals {ANIMALS[animals[0]]['emoji']} | Learn Animals & Food for Toddlers")
    tags = ["farm animals", "sharing is caring", "animal sounds", "feeding animals", "kindness for kids", *names]
    return tl, frame, title, "share-" + "-".join(animals), tags, \
        "Guess each animal's favorite snack and learn that sharing is caring!"


BUILDERS = {"jungle": build_jungle, "copyme": build_copyme, "sharing": build_sharing}
