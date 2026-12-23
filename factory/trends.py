"""Daily trend steering: what is doing well on YouTube right now, turned into gentle weights for each channel's
creative choices (scene, instrument, format, title wording).

  research -> data/trends/<channel>.json  (+ a readable <channel>.md report)
  channels read it with load() and pick with weighted()

We follow *themes* (a fireplace, a music box, animal sounds), never copy a video: no titles, thumbnails, footage
or melodies are taken from anyone. Music stays public-domain melodies arranged by our own synthesizer.

Weights never drop an option to zero and never repeat yesterday's pick, so the channel keeps its variety
(YouTube's "repetitive content" rules judge the whole channel).

Themes that trend but that we can't make yet are listed under "gaps": the weekly scene-builder task reads those
and adds a new original scene/object by pull request.
"""
import json
import math
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "data" / "trends"
MAX_AGE_DAYS = 4          # older research is ignored -> plain random picks
BOOST = 3.0               # the top trending option gets up to (1 + BOOST)x its normal weight

# keyword lexicons: option -> words that signal it in a title/tag (lower-case, matched on word boundaries)
LEXICON = {
    "cozy": {
        "scene": {
            "fireplace": ["fireplace", "fire place", "hearth", "by the fire", "living room", "crackling"],
            "cabin": ["cabin", "lake", "lodge", "log cabin", "chalet"],
            "village": ["village", "town", "street", "christmas market", "snowy night"],
        },
        "lead": {
            "piano": ["piano"],
            "harp": ["harp"],
            "music_box": ["music box", "musicbox"],
            "celesta": ["celesta", "bells", "chimes", "glockenspiel"],
            "jazz_piano": ["jazz", "jazzy", "electric piano"],
        },
        "mood": {
            "Cozy": ["cozy", "cosy"], "Peaceful": ["peaceful"], "Soothing": ["soothing"], "Warm": ["warm"],
            "Relaxing": ["relaxing", "relax"], "Calm": ["calm", "calming"], "Quiet": ["quiet"],
            "Gentle": ["gentle", "soft"],
        },
        # trending themes we can't draw/play yet -> weekly builder
        "gaps": {
            "train window": ["train"], "forest cabin": ["forest", "woods", "pine"],
            "coffee shop": ["coffee", "cafe", "café", "coffee shop"], "bedroom / reading nook": ["bedroom", "reading nook", "window seat"],
            "snowstorm": ["blizzard", "snowstorm", "snow storm"], "rain": ["rain", "rainy"],
            "lofi": ["lofi", "lo-fi", "lo fi"], "guitar": ["guitar"],
            "strings / orchestra": ["orchestra", "orchestral", "strings", "violin"],
            "christmas tree close-up": ["christmas tree", "tree lights"], "kitchen / baking": ["kitchen", "baking", "cookies"],
            "northern lights": ["northern lights", "aurora"], "santa's workshop": ["workshop", "north pole", "santa"],
        },
    },
    "kids": {
        "format": {
            "jungle": ["animal", "animals", "jungle", "zoo", "animal sounds", "safari"],
            "copyme": ["funny", "comedy", "copy me", "dance", "silly", "freeze"],
            "sharing": ["sharing", "share", "kindness", "farm", "feeding", "snack"],
            "counting": ["count", "counting", "numbers", "123"],
            "colors": ["color", "colors", "colour", "colours", "rainbow"],
            "shadow": ["shadow", "guess", "who is hiding", "peekaboo", "peek a boo"],
        },
        "gaps": {
            "dinosaurs": ["dinosaur", "dinosaurs", "dino", "t-rex"], "vehicles": ["truck", "trucks", "car", "cars", "vehicles", "tractor", "train", "excavator"],
            "alphabet / phonics": ["abc", "alphabet", "phonics", "letters"], "shapes": ["shape", "shapes"],
            "bedtime": ["bedtime", "sleep", "lullaby"], "bath / potty / routines": ["bath", "potty", "brush teeth", "routine"],
            "body parts": ["head shoulders", "body parts"], "emotions": ["feelings", "emotions"],
            "fruits & veggies": ["fruit", "fruits", "vegetables", "veggies"], "opposites / sizes": ["big and small", "opposites"],
        },
    },
}
STOP = set("the and for with you your this shorts short music video videos from our new 2025 2026 hour hours minutes min".split())


# ---------------------------------------------------------------- scoring
def _has(text, word):
    return re.search(r"(?<![a-z0-9])" + re.escape(word) + r"(?![a-z0-9])", text) is not None


def analyse(channel, rows):
    """rows: from youtube.research(). Returns the trends dict saved to data/trends/<channel>.json."""
    lex = LEXICON.get(channel, {})
    dims = {d: {o: 0.0 for o in opts} for d, opts in lex.items()}
    examples = {d: {o: [] for o in opts} for d, opts in lex.items()}
    words = Counter()
    seen = set()
    for r in rows:
        if r["url"] in seen:
            continue
        seen.add(r["url"])
        text = (r["title"] + " " + " ".join(r.get("tags", []))).lower()
        score = math.log10(1 + r["views_per_day"])     # one viral video shouldn't decide everything
        for d, opts in lex.items():
            for o, kws in opts.items():
                if any(_has(text, k) for k in kws):
                    dims[d][o] += score
                    if len(examples[d][o]) < 3:
                        examples[d][o].append(r["title"][:90])
        for w in set(re.findall(r"[a-z']{3,}", r["title"].lower())) - STOP:
            words[w] += score
    weights = {}
    for d, sc in dims.items():
        if d == "gaps":
            continue
        top = max(sc.values()) or 1.0
        weights[d] = {o: round(1 + BOOST * s / top, 3) for o, s in sc.items()}
    total = sum(math.log10(1 + r["views_per_day"]) for r in rows) or 1.0
    gaps = sorted(({"theme": t, "share": round(s / total, 3), "examples": examples["gaps"][t]}
                   for t, s in dims.get("gaps", {}).items() if s > 0), key=lambda g: -g["share"])
    top = [{"title": r["title"], "channel": r["channel"], "views_per_day": r["views_per_day"], "url": r["url"]}
           for r in sorted({r["url"]: r for r in rows}.values(), key=lambda r: -r["views_per_day"])[:20]]
    return {"channel": channel, "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "videos_analysed": len(seen), "weights": weights, "gaps": gaps,
            "title_words": [w for w, _ in words.most_common(30)], "top": top}


def save(channel, trends, report_md=None):
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / f"{channel}.json").write_text(json.dumps(trends, indent=1, ensure_ascii=False))
    if report_md:
        (DIR / f"{channel}.md").write_text(report_md)


# ---------------------------------------------------------------- used by channels
def load(channel):
    """Fresh trends for a channel, or None (missing / too old / unreadable)."""
    try:
        t = json.loads((DIR / f"{channel}.json").read_text())
        age = datetime.now(timezone.utc) - datetime.fromisoformat(t["generated"])
        return t if age.total_seconds() < MAX_AGE_DAYS * 86400 and t.get("videos_analysed") else None
    except Exception:
        return None


def weighted(rng, options, trends, dim, base=None, avoid=()):
    """Pick one of `options`: base weight x trend weight, skipping `avoid` (e.g. yesterday's pick) when possible."""
    opts = [o for o in options if o not in avoid] or list(options)
    tw = ((trends or {}).get("weights") or {}).get(dim, {})
    w = [(base or {}).get(o, 1.0) * tw.get(o, 1.0) for o in opts]
    return str(opts[int(rng.choice(len(opts), p=[x / sum(w) for x in w]))])
