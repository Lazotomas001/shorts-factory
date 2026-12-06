"""Original cute animals and foods, drawn procedurally with PIL (no copyrighted assets).

draw_animal(d, kind, cx, cy, s, t, ...) draws a chibi animal (big head on a small body)
centered on (cx, cy) with overall half-height ~s.
"""
import math

from channels.cartoon_art import shade

INK = (45, 35, 45)

# kind: name, plural, sound line, body, belly/muzzle, ears, nose, extra
ANIMALS = {
    # farm
    "cow": dict(name="cow", plural="cows", sound="Moo! Moo!", body=(250, 250, 245), accent=(255, 190, 200),
                ears="side", nose="muzzle", extra="cow", food="grass", emoji="🐮"),
    "pig": dict(name="pig", plural="pigs", sound="Oink oink!", body=(255, 180, 200), accent=(255, 140, 170),
                ears="pointy", nose="snout", extra=None, food="apple", emoji="🐷"),
    "chick": dict(name="chick", plural="chicks", sound="Cheep cheep!", body=(255, 222, 70), accent=(255, 150, 40),
                  ears=None, nose="beak", extra="bird", food="corn", emoji="🐥"),
    "bunny": dict(name="bunny", plural="bunnies", sound="Sniff sniff!", body=(240, 235, 240), accent=(255, 180, 200),
                  ears="long", nose="dot", extra="whiskers", food="carrot", emoji="🐰"),
    "dog": dict(name="puppy", plural="puppies", sound="Woof woof!", body=(205, 150, 95), accent=(245, 220, 185),
                ears="floppy", nose="dot", extra="patch", food="bone", emoji="🐶"),
    "cat": dict(name="kitty", plural="kitties", sound="Meow!", body=(255, 170, 80), accent=(255, 235, 200),
                ears="pointy", nose="dot", extra="whiskers", food="fish", emoji="🐱"),
    "sheep": dict(name="sheep", plural="sheep", sound="Baa baa!", body=(90, 80, 90), accent=(250, 250, 250),
                  ears="side", nose="dot", extra="wool", food="grass", emoji="🐑"),
    "duck": dict(name="duck", plural="ducks", sound="Quack quack!", body=(250, 250, 250), accent=(255, 160, 40),
                 ears=None, nose="bill", extra="bird", food="bread", emoji="🦆"),
    # jungle
    "lion": dict(name="lion", plural="lions", sound="Roar!", body=(250, 195, 80), accent=(255, 235, 180),
                 ears="round", nose="dot", extra="mane", food="meat", emoji="🦁"),
    "monkey": dict(name="monkey", plural="monkeys", sound="Ooh ooh, ah ah!", body=(150, 100, 65), accent=(245, 210, 170),
                   ears="monkey", nose="none", extra="face", food="banana", emoji="🐵"),
    "elephant": dict(name="elephant", plural="elephants", sound="Pa-woo!", body=(165, 175, 200), accent=(255, 190, 200),
                     ears="elephant", nose="trunk", extra=None, food="peanut", emoji="🐘"),
    "parrot": dict(name="parrot", plural="parrots", sound="Squawk! Hello!", body=(235, 60, 60), accent=(255, 210, 50),
                   ears=None, nose="hook", extra="bird", food="corn", emoji="🦜"),
    "tiger": dict(name="tiger", plural="tigers", sound="Grrr!", body=(255, 140, 40), accent=(255, 245, 230),
                  ears="round", nose="dot", extra="stripes", food="meat", emoji="🐯"),
    "frog": dict(name="frog", plural="frogs", sound="Ribbit ribbit!", body=(110, 200, 90), accent=(220, 245, 170),
                 ears=None, nose="none", extra="frog", food="bug", emoji="🐸"),
    "snake": dict(name="snake", plural="snakes", sound="Hiss hiss!", body=(120, 200, 110), accent=(255, 230, 120),
                  ears=None, nose="none", extra="snake", food="bug", emoji="🐍"),
    "hippo": dict(name="hippo", plural="hippos", sound="Hungry hungry hum!", body=(170, 150, 210), accent=(255, 190, 210),
                  ears="tiny", nose="hippo", extra=None, food="melon", emoji="🦛"),
}
FARM = ["cow", "pig", "chick", "bunny", "dog", "cat", "sheep", "duck"]
JUNGLE = ["lion", "monkey", "elephant", "parrot", "tiger", "frog", "snake", "hippo"]


def _ell(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def _eyes(d, cx, cy, r, t, happy=False, look=0.0):
    blink = (t % 3.7) < 0.12
    for sx in (-1, 1):
        ex, ey = cx + sx * r * 0.36, cy
        if blink or happy:
            d.arc([ex - r * 0.16, ey - r * 0.1, ex + r * 0.16, ey + r * 0.16], 200, 340, fill=INK, width=max(4, int(r / 14)))
        else:
            _ell(d, ex, ey, r * 0.15, r * 0.19, fill="white", outline=INK, width=max(3, int(r / 30)))
            px = ex + look * r * 0.05
            _ell(d, px, ey + r * 0.03, r * 0.09, r * 0.12, fill=INK)
            _ell(d, px - r * 0.03, ey - r * 0.03, r * 0.035, r * 0.035, fill="white")
    for sx in (-1, 1):
        _ell(d, cx + sx * r * 0.58, cy + r * 0.25, r * 0.12, r * 0.07, fill=(255, 150, 170))


def _mouth(d, cx, cy, r, mouth):
    if mouth > 0.05:
        h = r * 0.25 * mouth
        _ell(d, cx, cy + h / 2, r * 0.16, h / 2 + 4, fill=(130, 35, 55), outline=INK, width=max(3, int(r / 30)))
    else:
        w = max(4, int(r / 16))
        d.arc([cx - r * 0.2, cy - r * 0.12, cx, cy + r * 0.08], 20, 160, fill=INK, width=w)
        d.arc([cx, cy - r * 0.12, cx + r * 0.2, cy + r * 0.08], 20, 160, fill=INK, width=w)


def draw_animal(d, kind, cx, cy, s, t, mouth=0.0, happy=False, look=0.0, bob=True):
    a = ANIMALS[kind]
    body, acc = a["body"], a["accent"]
    dark = shade(body, 0.55) if sum(body) > 200 else (30, 25, 30)
    ow = max(4, int(s / 22))
    if bob:
        cy += math.sin(t * 3 + cx) * s * 0.02
    hr = s * 0.55                     # head radius
    hx, hy = cx, cy - s * 0.25        # head center
    bx, by = cx, cy + s * 0.45        # body center
    ex = a["extra"]

    if ex == "snake":
        # coiled body + head on top
        for i, (ox, oy, rr) in enumerate(((0, 0.75, 0.62), (0, 0.5, 0.5), (0, 0.28, 0.4))):
            _ell(d, cx + ox * s, cy + oy * s, rr * s, rr * s * 0.45, fill=body if i % 2 == 0 else shade(body, 0.85),
                 outline=dark, width=ow)
        hy = cy - s * 0.15
        _ell(d, hx, hy, hr * 0.9, hr * 0.75, fill=body, outline=dark, width=ow)
        _eyes(d, hx, hy - hr * 0.15, hr * 0.9, t, happy, look)
        tongue = (t * 2) % 1 < 0.4
        if tongue and mouth < 0.05:
            d.line([hx, hy + hr * 0.45, hx, hy + hr * 0.8], fill=(220, 40, 60), width=ow)
            d.line([hx, hy + hr * 0.8, hx - hr * 0.1, hy + hr * 0.95], fill=(220, 40, 60), width=ow)
            d.line([hx, hy + hr * 0.8, hx + hr * 0.1, hy + hr * 0.95], fill=(220, 40, 60), width=ow)
        _mouth(d, hx, hy + hr * 0.3, hr * 0.9, mouth)
        return

    # ---- body (behind head)
    if ex == "bird":
        # one round body, head merged
        _ell(d, cx, cy + s * 0.1, s * 0.75, s * 0.8, fill=body, outline=dark, width=ow)
        flap = math.sin(t * 10) * 0.15 if mouth > 0.05 else math.sin(t * 2) * 0.05
        for sx in (-1, 1):
            _ell(d, cx + sx * s * 0.72, cy + s * (0.25 - flap * sx * sx), s * 0.22, s * 0.38,
                 fill=shade(body, 0.85), outline=dark, width=ow)
        for sx in (-1, 1):
            d.line([cx + sx * s * 0.25, cy + s * 0.85, cx + sx * s * 0.25, cy + s * 1.0], fill=acc, width=ow * 2)
        if kind == "chick":
            for k in (-1, 0, 1):
                _ell(d, cx + k * s * 0.1, cy - s * 0.72, s * 0.06, s * 0.12, fill=body, outline=dark, width=ow // 2)
        if kind == "parrot":
            _ell(d, cx, cy + s * 0.45, s * 0.45, s * 0.35, fill=acc)
            for k, c in enumerate(((60, 120, 230), (60, 190, 90), (255, 210, 50))):
                d.polygon([(cx - s * 0.1 + k * s * 0.1, cy + s * 0.8), (cx + k * s * 0.1, cy + s * 0.8),
                           (cx - s * 0.05 + k * s * 0.15, cy + s * 1.25)], fill=c, outline=dark)
        fy = cy - s * 0.15
        _eyes(d, cx, fy, s * 0.6, t, happy, look)
        beak_c = acc if kind != "parrot" else (60, 60, 70)
        if a["nose"] == "bill":
            _ell(d, cx, fy + s * 0.3, s * 0.26, s * 0.1 + s * 0.12 * mouth, fill=beak_c, outline=dark, width=ow // 2)
        elif a["nose"] == "hook":
            d.polygon([(cx - s * 0.14, fy + s * 0.15), (cx + s * 0.14, fy + s * 0.15), (cx, fy + s * (0.45 + 0.1 * mouth))],
                      fill=(250, 240, 220), outline=dark)
        else:
            o = s * 0.08 * mouth
            d.polygon([(cx - s * 0.12, fy + s * 0.2), (cx + s * 0.12, fy + s * 0.2), (cx, fy + s * 0.32 - o)], fill=beak_c, outline=dark)
            d.polygon([(cx - s * 0.1, fy + s * 0.22 + o), (cx + s * 0.1, fy + s * 0.22 + o), (cx, fy + s * 0.36 + o)], fill=shade(beak_c, 0.85), outline=dark)
        return

    if ex == "frog":
        _ell(d, bx, by, s * 0.7, s * 0.5, fill=body, outline=dark, width=ow)
        _ell(d, bx, by + s * 0.05, s * 0.45, s * 0.32, fill=acc)
        for sx in (-1, 1):
            _ell(d, bx + sx * s * 0.55, by + s * 0.42, s * 0.25, s * 0.1, fill=body, outline=dark, width=ow)
        _ell(d, hx, hy + s * 0.15, hr * 1.15, hr * 0.7, fill=body, outline=dark, width=ow)
        for sx in (-1, 1):
            _ell(d, hx + sx * hr * 0.5, hy - hr * 0.35, hr * 0.33, hr * 0.33, fill=body, outline=dark, width=ow)
        _eyes(d, hx, hy - hr * 0.35, hr * 1.35, t, happy, look)
        w = s * 0.4
        if mouth > 0.05:
            _ell(d, hx, hy + hr * 0.4, w * 0.6, hr * 0.25 * mouth + 6, fill=(130, 35, 55), outline=dark, width=ow // 2)
        else:
            d.arc([hx - w, hy - hr * 0.3, hx + w, hy + hr * 0.55], 25, 155, fill=dark, width=ow)
        return

    # four-legged / standing animals
    if ex == "mane":
        for i in range(14):
            ang = i / 14 * 2 * math.pi + math.sin(t * 2) * 0.03
            _ell(d, hx + math.cos(ang) * hr * 1.05, hy + math.sin(ang) * hr * 1.05, hr * 0.38, hr * 0.38,
                 fill=(200, 110, 40), outline=shade((200, 110, 40), 0.7), width=ow // 2)
    _ell(d, bx, by, s * 0.5, s * 0.45, fill=body, outline=dark, width=ow)
    _ell(d, bx, by + s * 0.05, s * 0.3, s * 0.3, fill=acc if ex not in ("wool",) else shade(acc, 0.95))
    for sx in (-1, 1):
        _ell(d, bx + sx * s * 0.28, by + s * 0.42, s * 0.16, s * 0.1, fill=shade(body, 0.85), outline=dark, width=ow)
    if ex == "wool":
        for i in range(10):
            ang = i / 10 * 2 * math.pi
            _ell(d, bx + math.cos(ang) * s * 0.38, by + math.sin(ang) * s * 0.3, s * 0.2, s * 0.2, fill=acc, outline=(200, 200, 205), width=ow // 2)
        _ell(d, bx, by, s * 0.4, s * 0.33, fill=acc)
        for i in range(12):
            ang = i / 12 * 2 * math.pi
            _ell(d, hx + math.cos(ang) * hr * 0.95, hy - hr * 0.2 + math.sin(ang) * hr * 0.75, hr * 0.32, hr * 0.32,
                 fill=acc, outline=(200, 200, 205), width=ow // 2)

    # ---- ears (behind head)
    ears = a["ears"]
    if ears == "long":
        for sx in (-1, 1):
            tip = math.sin(t * 3 + sx) * 0.05
            _ell(d, hx + sx * hr * (0.35 + tip), hy - hr * 1.25, hr * 0.22, hr * 0.6, fill=body, outline=dark, width=ow)
            _ell(d, hx + sx * hr * (0.35 + tip), hy - hr * 1.2, hr * 0.1, hr * 0.42, fill=acc)
    elif ears == "pointy":
        for sx in (-1, 1):
            d.polygon([(hx + sx * hr * 0.3, hy - hr * 0.75), (hx + sx * hr * 0.9, hy - hr * 0.45),
                       (hx + sx * hr * 0.8, hy - hr * 1.15)], fill=body, outline=dark, width=ow)
            d.polygon([(hx + sx * hr * 0.45, hy - hr * 0.7), (hx + sx * hr * 0.78, hy - hr * 0.55),
                       (hx + sx * hr * 0.74, hy - hr * 0.95)], fill=acc)
    elif ears in ("round", "tiny"):
        k = 0.28 if ears == "round" else 0.16
        for sx in (-1, 1):
            _ell(d, hx + sx * hr * 0.68, hy - hr * 0.7, hr * k, hr * k, fill=body, outline=dark, width=ow)
            _ell(d, hx + sx * hr * 0.68, hy - hr * 0.7, hr * k * 0.5, hr * k * 0.5, fill=acc)
    elif ears == "side":
        for sx in (-1, 1):
            _ell(d, hx + sx * hr * 1.05, hy - hr * 0.25, hr * 0.32, hr * 0.15, fill=body if ex != "wool" else (90, 80, 90),
                 outline=dark, width=ow)
        if ex == "cow":
            for sx in (-1, 1):
                d.polygon([(hx + sx * hr * 0.35, hy - hr * 0.8), (hx + sx * hr * 0.55, hy - hr * 0.75),
                           (hx + sx * hr * 0.55, hy - hr * 1.2)], fill=(255, 235, 170), outline=dark, width=ow // 2)
    elif ears == "floppy":
        for sx in (-1, 1):
            flop = math.sin(t * 3 + sx) * hr * 0.04
            _ell(d, hx + sx * hr * 0.9, hy + flop, hr * 0.25, hr * 0.5, fill=shade(body, 0.7), outline=dark, width=ow)
    elif ears == "elephant":
        flap = math.sin(t * 2.5) * hr * 0.06
        for sx in (-1, 1):
            _ell(d, hx + sx * (hr * 1.0 + flap), hy, hr * 0.6, hr * 0.7, fill=body, outline=dark, width=ow)
            _ell(d, hx + sx * (hr * 1.0 + flap), hy, hr * 0.38, hr * 0.48, fill=acc)
    elif ears == "monkey":
        for sx in (-1, 1):
            _ell(d, hx + sx * hr * 1.0, hy, hr * 0.3, hr * 0.3, fill=body, outline=dark, width=ow)
            _ell(d, hx + sx * hr * 1.0, hy, hr * 0.17, hr * 0.17, fill=acc)

    # ---- head
    if ex == "wool":
        _ell(d, hx, hy, hr * 0.7, hr * 0.85, fill=body, outline=dark, width=ow)
    else:
        _ell(d, hx, hy, hr, hr * 0.92, fill=body, outline=dark, width=ow)
    if ex == "cow":
        _ell(d, hx - hr * 0.45, hy - hr * 0.4, hr * 0.28, hr * 0.22, fill=(60, 50, 55))
        _ell(d, bx + s * 0.2, by - s * 0.1, s * 0.15, s * 0.12, fill=(60, 50, 55))
    if ex == "patch":
        _ell(d, hx + hr * 0.36, hy - hr * 0.02, hr * 0.27, hr * 0.27, fill=shade(body, 0.7))
    if ex == "stripes":
        for sx in (-1, 1):
            for k in range(3):
                y = hy - hr * 0.5 + k * hr * 0.25
                d.polygon([(hx + sx * hr * 0.98, y), (hx + sx * hr * 0.6, y + hr * 0.06), (hx + sx * hr * 0.98, y + hr * 0.12)], fill=INK)
        for k in (-1, 0, 1):
            d.polygon([(hx + k * hr * 0.2 - hr * 0.05, hy - hr * 0.9), (hx + k * hr * 0.2 + hr * 0.05, hy - hr * 0.9),
                       (hx + k * hr * 0.2, hy - hr * 0.6)], fill=INK)
    if ex == "face":
        _ell(d, hx, hy + hr * 0.12, hr * 0.78, hr * 0.68, fill=acc)

    _eyes(d, hx, hy - hr * 0.15, hr, t, happy, look)
    nose = a["nose"]
    my = hy + hr * 0.35
    if nose == "muzzle":
        _ell(d, hx, hy + hr * 0.45, hr * 0.55, hr * 0.35, fill=acc, outline=dark, width=ow // 2)
        for sx in (-1, 1):
            _ell(d, hx + sx * hr * 0.2, hy + hr * 0.38, hr * 0.07, hr * 0.09, fill=shade(acc, 0.6))
        my = hy + hr * 0.55
    elif nose == "snout":
        _ell(d, hx, hy + hr * 0.3, hr * 0.32, hr * 0.24, fill=acc, outline=dark, width=ow // 2)
        for sx in (-1, 1):
            _ell(d, hx + sx * hr * 0.11, hy + hr * 0.3, hr * 0.06, hr * 0.09, fill=shade(acc, 0.6))
        my = hy + hr * 0.6
    elif nose == "dot":
        _ell(d, hx, hy + hr * 0.2, hr * 0.1, hr * 0.07, fill=INK if kind not in ("bunny",) else (255, 130, 160))
    elif nose == "trunk":
        sw = math.sin(t * 2.2) * hr * 0.15
        pts = [(hx - hr * 0.16, hy + hr * 0.15), (hx + hr * 0.16, hy + hr * 0.15),
               (hx + hr * 0.12 + sw, hy + hr * 0.95), (hx + hr * 0.35 + sw * 1.5, hy + hr * 1.1),
               (hx + hr * 0.3 + sw * 1.5, hy + hr * 1.25), (hx - hr * 0.12 + sw, hy + hr * 1.05)]
        d.polygon(pts, fill=body, outline=dark, width=ow)
        my = hy + hr * 0.45
        if mouth > 0.05:
            _mouth(d, hx - hr * 0.35, my, hr, mouth)
        return
    elif nose == "hippo":
        _ell(d, hx, hy + hr * 0.45, hr * 0.8, hr * 0.45, fill=shade(body, 1.1), outline=dark, width=ow // 2)
        for sx in (-1, 1):
            _ell(d, hx + sx * hr * 0.3, hy + hr * 0.3, hr * 0.07, hr * 0.05, fill=INK)
        my = hy + hr * 0.6
    if ex == "whiskers":
        for sx in (-1, 1):
            for k in (-1, 1):
                d.line([hx + sx * hr * 0.25, hy + hr * 0.25, hx + sx * hr * 0.8, hy + hr * (0.2 + k * 0.12)], fill=INK, width=max(2, ow // 2))
    _mouth(d, hx, my, hr, mouth)


# ---------------------------------------------------------------- food
FOOD_NAMES = {"grass": "grass", "apple": "an apple", "corn": "corn", "carrot": "a carrot", "bone": "a bone",
              "fish": "a fish", "bread": "bread", "banana": "a banana", "peanut": "peanuts", "melon": "a watermelon",
              "meat": "a yummy snack", "bug": "a bug"}


def draw_food(d, kind, cx, cy, s):
    ow = max(3, int(s / 14))
    if kind == "carrot":
        d.polygon([(cx - s * 0.3, cy - s * 0.5), (cx + s * 0.3, cy - s * 0.5), (cx, cy + s)], fill=(255, 140, 30), outline=INK, width=ow)
        for k in (-1, 0, 1):
            d.line([cx, cy - s * 0.5, cx + k * s * 0.25, cy - s * 0.95], fill=(70, 170, 60), width=ow * 2)
    elif kind == "corn":
        _ell(d, cx, cy, s * 0.35, s * 0.85, fill=(255, 215, 60), outline=INK, width=ow)
        for i in range(-3, 4):
            for j in (-1, 0, 1):
                _ell(d, cx + j * s * 0.15, cy + i * s * 0.2, s * 0.06, s * 0.07, fill=(240, 180, 30))
        for sx in (-1, 1):
            d.polygon([(cx, cy + s * 0.9), (cx + sx * s * 0.45, cy - s * 0.2), (cx + sx * s * 0.1, cy + s * 0.2)], fill=(90, 180, 70), outline=INK)
    elif kind == "bone":
        d.rectangle([cx - s * 0.6, cy - s * 0.15, cx + s * 0.6, cy + s * 0.15], fill=(250, 245, 230), outline=INK, width=ow)
        for sx in (-1, 1):
            for sy in (-1, 1):
                _ell(d, cx + sx * s * 0.65, cy + sy * s * 0.18, s * 0.2, s * 0.2, fill=(250, 245, 230), outline=INK, width=ow)
        d.rectangle([cx - s * 0.6, cy - s * 0.13, cx + s * 0.6, cy + s * 0.13], fill=(250, 245, 230))
    elif kind == "grass":
        for k in range(-3, 4):
            d.polygon([(cx + k * s * 0.15 - s * 0.08, cy + s * 0.6), (cx + k * s * 0.15 + s * 0.08, cy + s * 0.6),
                       (cx + k * s * 0.22, cy - s * 0.6 + abs(k) * s * 0.1)], fill=(90, 190, 70), outline=INK)
        d.rectangle([cx - s * 0.55, cy + s * 0.25, cx + s * 0.55, cy + s * 0.4], fill=(240, 90, 90), outline=INK, width=ow // 2)
    elif kind == "banana":
        outer = [(cx + math.cos(a) * s * 0.95, cy - s * 0.55 + math.sin(a) * s * 0.95) for a in
                 [math.radians(v) for v in range(25, 156, 10)]]
        inner = [(cx + math.cos(a) * s * 0.75, cy - s * 0.75 + math.sin(a) * s * 0.85) for a in
                 [math.radians(v) for v in range(155, 24, -10)]]
        d.polygon(outer + inner, fill=(255, 225, 60), outline=INK, width=ow)
        d.line([outer[-1], (outer[-1][0] - s * 0.08, outer[-1][1] - s * 0.15)], fill=(120, 90, 40), width=ow * 2)
    elif kind == "bread":
        d.rounded_rectangle([cx - s * 0.6, cy - s * 0.3, cx + s * 0.6, cy + s * 0.5], radius=int(s * 0.15), fill=(240, 190, 110), outline=INK, width=ow)
        _ell(d, cx - s * 0.28, cy - s * 0.3, s * 0.35, s * 0.3, fill=(240, 190, 110), outline=INK, width=ow)
        _ell(d, cx + s * 0.28, cy - s * 0.3, s * 0.35, s * 0.3, fill=(240, 190, 110), outline=INK, width=ow)
        d.rectangle([cx - s * 0.55, cy - s * 0.3, cx + s * 0.55, cy + s * 0.45], fill=(240, 190, 110))
        d.rectangle([cx - s * 0.4, cy - s * 0.15, cx + s * 0.4, cy + s * 0.35], fill=(255, 235, 190))
    elif kind == "peanut":
        for ox in (-0.35, 0.35):
            _ell(d, cx + ox * s, cy, s * 0.4, s * 0.32, fill=(225, 180, 120), outline=INK, width=ow)
        _ell(d, cx, cy, s * 0.25, s * 0.25, fill=(225, 180, 120))
    elif kind == "melon":
        d.pieslice([cx - s, cy - s * 0.8, cx + s, cy + s * 1.2], 180, 360, fill=(80, 170, 70), outline=INK, width=ow)
        d.pieslice([cx - s * 0.85, cy - s * 0.65, cx + s * 0.85, cy + s * 1.05], 180, 360, fill=(255, 90, 100))
        for k in (-0.4, 0, 0.4):
            _ell(d, cx + k * s, cy - s * 0.25, s * 0.05, s * 0.08, fill=INK)
    elif kind == "meat":  # a drumstick-shaped "snack", kept cartoony
        _ell(d, cx - s * 0.15, cy - s * 0.1, s * 0.5, s * 0.45, fill=(200, 110, 60), outline=INK, width=ow)
        d.line([cx + s * 0.2, cy + s * 0.2, cx + s * 0.7, cy + s * 0.65], fill=(250, 245, 230), width=int(s * 0.18))
        _ell(d, cx + s * 0.72, cy + s * 0.68, s * 0.13, s * 0.13, fill=(250, 245, 230), outline=INK, width=ow // 2)
    elif kind == "bug":
        _ell(d, cx, cy, s * 0.4, s * 0.3, fill=(80, 80, 220), outline=INK, width=ow)
        for sx in (-1, 1):
            _ell(d, cx + sx * s * 0.25, cy - s * 0.35, s * 0.25, s * 0.15, fill=(220, 240, 255), outline=INK, width=ow // 2)
    elif kind in ("apple", "fish"):
        from channels.cartoon_art import draw_object
        draw_object(d, kind, cx, cy, s * 0.8, (235, 64, 52) if kind == "apple" else (255, 146, 43))
    else:
        raise ValueError(kind)


def heart(d, cx, cy, s, color=(255, 80, 130)):
    _ell(d, cx - s * 0.5, cy - s * 0.25, s * 0.5, s * 0.5, fill=color)
    _ell(d, cx + s * 0.5, cy - s * 0.25, s * 0.5, s * 0.5, fill=color)
    d.polygon([(cx - s * 0.97, cy - s * 0.1), (cx + s * 0.97, cy - s * 0.1), (cx, cy + s)], fill=color)
