#!/usr/bin/env python3
"""Render "The World in One Day" — the front page for Thursday 3 December 2026.

Draws a 1024x1024 newspaper front page (44 stories: hero, obituary, three
features, 39 briefs in five regional/beat sections, plus a sport strip)
with Pillow and system fonts only. Deterministic: same input, same bytes.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 26
CW = W - 2 * MARGIN

PAPER = (248, 244, 235)
INK = (26, 24, 21)
RED = (158, 24, 34)
NAVY = (30, 55, 92)
GREY = (96, 92, 83)
RULE = (44, 41, 36)
BAND = (26, 24, 21)
CREAM = (248, 244, 235)

FD = "/usr/share/fonts/truetype/"
SERIF = "dejavu/DejaVuSerif.ttf"
SERIFB = "dejavu/DejaVuSerif-Bold.ttf"
SERIFI = "liberation/LiberationSerif-Italic.ttf"
SANS = "liberation/LiberationSans-Regular.ttf"
SANSB = "liberation/LiberationSans-Bold.ttf"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


def textw(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, text, f, width):
    """Greedy word wrap measured with the real font; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if textw(d, trial, f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, f, lh, fill=INK):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def mixed_lines(d, lead, body, f_lead, f_body, width):
    """Wrap a paragraph whose first segment (the lead-in) uses a bold font.

    Returns list of (segments, ) where each line is a list of (text, font).
    Simplification: measure lead+body as one string with body font widths,
    then split the first line so the lead part is drawn bold. To keep the
    measuring honest we wrap using per-word fonts.
    """
    words = []
    for w in lead.split():
        words.append((w, f_lead))
    for w in body.split():
        words.append((w, f_body))
    lines, cur, cur_w = [], [], 0.0
    space_w = textw(d, " ", f_body)
    for w, f in words:
        ww = textw(d, w, f)
        add = ww if not cur else ww + space_w
        if cur and cur_w + add > width:
            lines.append(cur)
            cur, cur_w = [(w, f)], ww
        else:
            cur.append((w, f))
            cur_w += add
    if cur:
        lines.append(cur)
    return lines


def draw_mixed(d, x, y, lines, lh, fill=INK):
    for line in lines:
        cx = x
        for i, (w, f) in enumerate(line):
            if i:
                cx += d.textlength(" ", font=f)
            d.text((cx, y), w, font=f, fill=fill)
            cx += d.textlength(w, font=f)
        y += lh
    return y


# ---------------------------------------------------------------- stories

HERO = {
    "kicker": "BEIJING  ·  STATE VISIT",
    "headline": "Kim Jong Un in Beijing: China Ties Are Pyongyang's \u201cPrimary Strategic Task\u201d",
    "deck": "An armoured train rolls into the Chinese capital for a summit both sides call a \u201cfirm choice\u201d",
    "body": (
        "North Korea's leader arrived in Beijing by armoured train on a state visit at "
        "President Xi Jinping's invitation. At their summit Kim told Xi that deepening "
        "ties with China is Pyongyang's \u201cprimary strategic task\u201d and a \u201cfirm choice\u201d, "
        "KCNA reported \u2014 a visit that leads front pages across Asia this morning."
    ),
}

OBIT = {
    "tag": "OBITUARY",
    "name": "WARREN BUFFETT",
    "years": "1930 \u2013 2026",
    "headline": "The \u201cOracle of Omaha\u201d who built a $1.2 trillion empire dies at 96",
    "body": (
        "Warren Buffett, who built Berkshire Hathaway into a $1.2 trillion "
        "conglomerate and became the world's most watched investor, died "
        "peacefully aged 96. He retired as CEO at end-2025; Greg Abel "
        "succeeded him, with Howard Buffett as chairman."
    ),
}

FEATURES = [
    {
        "kicker": "UNITED NATIONS",
        "headline": "UN: War Crimes by Both Sides in Lebanon",
        "body": (
            "A UN report finds Israel and Hezbollah both committed war crimes in this "
            "year's Lebanon war. Rights chief Volker T\u00fcrk urges states to tie military "
            "support to the law. 4,000+ killed since March."
        ),
    },
    {
        "kicker": "BRUSSELS  ·  NATO",
        "headline": "Rubio Warns the War Could \u201cMetastasize\u201d",
        "body": (
            "US Secretary of State Marco Rubio warned that the Russia\u2013Ukraine war could "
            "spill over, posing \u201calmost unimaginable\u201d dangers, ahead of a NATO foreign "
            "ministers' meeting in Brussels."
        ),
    },
    {
        "kicker": "BEIJING  ·  SWIMMING",
        "headline": "Six World Records in One Day in the Pool",
        "body": (
            "South Africa's Pieter Coetz\u00e9, 22, swam 47.89 in the 100m backstroke at the "
            "short-course worlds \u2014 first man under 48 seconds \u2014 beating Hubert K\u00f3s (48.36)."
        ),
    },
]

SECTIONS = [
    ("EUROPE", [
        ("POLAND \u2014", "PM Tusk says the previous government wiretapped his calls with Pegasus spyware, even during his European Council years."),
        ("FRANCE \u2014", "PM Lecornu takes a first formal step toward forcing the 2027 budget through parliament without a vote, under Article 49.3."),
        ("BRITAIN \u2014", "17 new UK sanctions target Russia's space ambitions, announced by the foreign minister at NATO in Brussels."),
        ("BALTICS \u2014", "Latvia tightens its crossings with Russia but keeps them open; Estonia has suspended travel across its Russian border."),
        ("ROMANIA \u2014", "Bucharest asks NATO allies for more counter-drone help after repeated Russian drone breaches of its airspace."),
        ("SPAIN \u2014", "King Felipe VI and Queen Letizia attend the Toledo funeral Mass for the 69 victims of the 28 October train collision near Urda."),
        ("FRANCE \u2014", "A Paris appeals court upholds ex-president Nicolas Sarkozy's five-year prison sentence over Libyan campaign funds."),
    ]),
    ("MIDDLE EAST & AFRICA", [
        ("WEST BANK \u2014", "Israeli troops demolish six settler outposts near Ramallah in a rare crackdown; 13 settlers are arrested."),
        ("ISRAEL \u2014", "Tests of the new Arrow-4 missile defence system succeeded, Israel says; serial production is the aim."),
        ("IRAN \u2014", "The US Treasury says its campaign to isolate Iran's economy and oil networks is working, with more measures planned."),
        ("SUDAN \u2014", "The UAE withdraws from the four-country group seeking to end Sudan's civil war, which has displaced millions since 2023."),
        ("WEST BANK \u2014", "Pope Leo XIV condemns attacks on Palestinian churches and a monastery as \u201cracist\u201d and \u201canti-Christian\u201d."),
        ("CONGO \u2014", "Aid cuts and broken water systems gave the deadliest Ebola outbreak a two-month head start; nearly 800 died."),
        ("JERUSALEM \u2014", "UNESCO recognises the sesame bread Ka'ak Al-Quds as Palestinian cultural heritage."),
    ]),
    ("ASIA-PACIFIC", [
        ("INDIA \u2014", "The Lok Sabha passes the delimitation and parliament-expansion bills 363\u2013166; Congress youth protests as the upper house debates."),
        ("PAPUA \u2014", "Six killed as attackers torch dozens of buildings around the independence anniversary in Indonesia's Papua."),
        ("PAKISTAN \u2014", "An IED blast in Bannu kills three children and injures 17 as school rickshaws pass."),
        ("BEIJING \u2014", "KCNA quotes Kim calling the China partnership \u201cthe most unique, sincere and solid\u201d."),
        ("RUSSIA \u2014", "Moscow says the arrested Japanese reporter Yuki Imai was engaged in \u201cnon-journalistic activity\u201d."),
        ("PACIFIC \u2014", "El Ni\u00f1o drought pushes island communities to the brink; on Fiji's Vatulele, families haul water 2 km by wheelbarrow."),
        ("MEXICO \u2014", "A magnitude 6.8 earthquake rattles southern Mexico and is felt in Mexico City."),
        ("PAKISTAN \u2014", "Jailed Imran Khan may hold the key to the army-backed plan to split the four provinces into smaller units."),
    ]),
    ("AMERICAS", [
        ("FORD \u2014", "Nearly 800,000 Bronco and Escape SUVs are recalled globally over a carbon-monoxide leak risk possibly linked to two deaths."),
        ("MEXICO \u2014", "Lawmakers camp inside the electoral authority as nationwide protests are planned."),
        ("TRADE \u2014", "Mexico and the US could reach an interim trade deal by mid-December if Washington cuts Section 232 tariffs."),
        ("TEXAS \u2014", "A federal judge temporarily halts the firing-squad execution of Fort Hood gunman Nidal Hasan."),
        ("CALIFORNIA \u2014", "A storm threatens the south with heavy rain and dangerous flooding; one person is presumed dead near Los Angeles."),
    ]),
    ("BUSINESS \u00b7 TECH \u00b7 SCIENCE", [
        ("SALESFORCE \u2014", "Beats on revenue ($11.63bn, +13%) but a soft fourth-quarter forecast sends shares down about 11% after hours."),
        ("WALL STREET \u2014", "Dow +0.63% to 51,257.32, a seventh straight gain; S&P 500 \u22120.04% to 7,401.26; Nasdaq \u22120.45% to 24,689.01."),
        ("US JOBS \u2014", "Private employers added 76,000 jobs in November (ADP); the official payroll report is due Friday."),
        ("META \u2014", "Near two cloud deals worth tens of billions each, with Google Cloud and Blackstone-backed Crux AI."),
        ("NVIDIA \u2014", "The US Justice Department subpoenas Nvidia in a probe of suspected AI-chip smuggling."),
        ("TWITCH \u2014", "CEO Dan Clancy is to step down after nearly four years running the Amazon-owned platform."),
        ("CHARACTER.AI \u2014", "The chatbot platform announces two bankruptcy sales in court filings."),
        ("SPACE \u2014", "Reuters exclusive: China tested a new space weapon in low Earth orbit in October, four sources say."),
        ("COBALT \u2014", "DR Congo, the world's top cobalt producer, halts cobalt exports to shore up prices."),
        ("SPACE FOOD \u2014", "NASA scientists grew strawberries, cucumbers and melons in chambers mimicking life aboard the ISS."),
        ("GAIA \u2014", "ESA unveils Gaia Data Release 4 from the retired space telescope."),
        ("DIRE WOLVES \u2014", "Colossal Biosciences adds two engineered dire-wolf pups, Baer and Ghost; the pack grows to five."),
    ]),
]

SPORT = [
    ("CHESS \u2014", "World champion Gukesh draws Game 7 with Sindarov in Geneva but still trails 2.5\u20134.5; Game 8 is today."),
    ("POOL \u2014", "Curzan (USA) breaks her own 100m backstroke record, 53.63 \u00b7 US mixed medley relay record 1:33.20 \u00b7 Pallister (AUS) smashes the 800m freestyle record, 7:51.70 \u00b7 Tang Qianting (CHN) 100m breaststroke record 1:02.17 \u00b7 Van Mathias first man under 55, 54.78."),
]

RAIL = ("IN NUMBERS \u2014 6 pool world records in one day  \u00b7  Dow 51,257, a 7th straight gain  \u00b7  "
        "800,000 Fords recalled  \u00b7  $1.2tn Berkshire  \u00b7  4,000+ dead in Lebanon")

FOOTER = ("Sources: Reuters \u00b7 BBC \u00b7 KCNA \u00b7 SwimSA \u00b7 SuperSport \u00b7 The Hindu \u00b7 ADP \u00b7 CNBC/AP \u00b7 Oxfam \u00b7 Vatican  \u2014  "
          "compiled on the morning of Thursday 3 December 2026 (WIB). One page, 44 stories.")


# ---------------------------------------------------------------- layout

def hero_art(d, x, y, w, h):
    """Simple geometric panel: night platform, armoured train, two flags."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    # platform
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(18, 32, 54))
    d.line([x, y + h - 18, x + w, y + h - 18], fill=(210, 200, 180), width=2)
    # train body
    tx, ty, tw, th = x + 26, y + h - 62, w - 190, 40
    d.rectangle([tx, ty, tx + tw, ty + th], fill=(196, 198, 204))
    d.rectangle([tx, ty, tx + tw, ty + 9], fill=(120, 34, 40))
    for i in range(7):
        wx = tx + 14 + i * (tw - 28) / 7
        d.rectangle([wx, ty + 15, wx + 22, ty + 27], fill=(40, 52, 74))
    for i in range(5):
        cx = tx + 22 + i * (tw - 44) / 4
        d.ellipse([cx - 6, ty + th - 4, cx + 6, ty + th + 8], fill=(30, 30, 32))
    # locomotive nose
    d.polygon([(tx + tw, ty + 6), (tx + tw + 26, ty + 20), (tx + tw + 26, ty + th),
               (tx + tw, ty + th)], fill=(170, 172, 178))
    # flags
    for fx, col in ((x + w - 108, (206, 42, 52)), (x + w - 62, (36, 84, 160))):
        d.line([fx, y + 14, fx, y + h - 18], fill=(225, 220, 205), width=3)
        d.polygon([(fx, y + 14), (fx + 34, y + 21), (fx, y + 30)], fill=col)
    d.text((x + 12, y + h - 15), "THE LEADER'S ARMOURED TRAIN IN BEIJING \u2014 KCNA VIA REUTERS",
           font=font(SANSB, 9), fill=(214, 208, 192))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    X0, X1 = MARGIN, W - MARGIN

    # ---- masthead
    d.line([X0, 14, X1, 14], fill=RULE, width=3)
    d.line([X0, 19, X1, 19], fill=RULE, width=1)
    title_f = font(SERIFB, 44)
    tw = textw(d, "The World in One Day", title_f)
    d.text(((W - tw) / 2, 24), "The World in One Day", font=title_f, fill=INK)
    y = 82
    dl_f = font(SANSB, 12.5)
    d.text((X0, y), "THURSDAY, 3 DECEMBER 2026", font=dl_f, fill=INK)
    mid = "MORNING EDITION"
    d.text(((W - textw(d, mid, dl_f)) / 2, y), mid, font=dl_f, fill=RED)
    right = "44 STORIES \u00b7 ONE PAGE"
    d.text((X1 - textw(d, right, dl_f), y), right, font=dl_f, fill=INK)
    y += 22
    d.line([X0, y, X1, y], fill=RULE, width=1)
    d.line([X0, y + 3, X1, y + 3], fill=RULE, width=3)
    y += 12

    # ---- numbers rail (a single centred line under the dateline rules)
    rail_f = font(SANSB, 11)
    rw = textw(d, RAIL, rail_f)
    d.text(((W - rw) / 2, y), RAIL, font=rail_f, fill=(64, 60, 53))
    y += 21

    # ---- hero + obituary row
    hero_w, obit_w, gap = 596, 360, 16
    hx, ox = X0, X0 + hero_w + gap
    row_top = y
    hy = row_top
    d.text((hx, hy), HERO["kicker"], font=font(SANSB, 12), fill=RED)
    hy += 18
    h_f = font(SERIFB, 25)
    lines = wrap(d, HERO["headline"], h_f, hero_w)
    hy = draw_lines(d, hx, hy, lines, h_f, 31)
    hy += 4
    deck_f = font(SERIFI, 13.5)
    hy = draw_lines(d, hx, hy, wrap(d, HERO["deck"], deck_f, hero_w), deck_f, 18, fill=(60, 56, 50))
    hy += 6
    body_f = font(SERIF, 11.5)
    hy = draw_lines(d, hx, hy, wrap(d, HERO["body"], body_f, hero_w), body_f, 15.5)
    row_bottom = hy

    # obituary box (border drawn after height is known)
    oy = row_top + 2
    ix = ox + 13
    iw = obit_w - 26
    d.rectangle([ox, oy, ox + obit_w, oy + 20], fill=BAND)
    tag_f = font(SANSB, 11.5)
    d.text((ox + (obit_w - textw(d, OBIT["tag"], tag_f)) / 2, oy + 4), OBIT["tag"], font=tag_f, fill=CREAM)
    oy += 28
    name_f = font(SERIFB, 21)
    nw = textw(d, OBIT["name"], name_f)
    d.text((ox + (obit_w - nw) / 2, oy), OBIT["name"], font=name_f, fill=INK)
    oy += 27
    yr_f = font(SERIF, 12)
    yw = textw(d, OBIT["years"], yr_f)
    d.text((ox + (obit_w - yw) / 2, oy), OBIT["years"], font=yr_f, fill=GREY)
    oy += 21
    oh_f = font(SERIFB, 14.5)
    oy = draw_lines(d, ix, oy, wrap(d, OBIT["headline"], oh_f, iw), oh_f, 19)
    oy += 4
    ob_f = font(SERIF, 11)
    oy = draw_lines(d, ix, oy, wrap(d, OBIT["body"], ob_f, iw), ob_f, 15)
    obit_bottom = oy + 10
    row_bottom = max(row_bottom, obit_bottom)
    d.rectangle([ox, row_top, ox + obit_w, row_bottom], outline=RULE, width=2)
    y = row_bottom + 14
    d.line([X0, y - 6, X1, y - 6], fill=RULE, width=1)

    # ---- features row (three columns)
    col_w = (CW - 2 * 16) // 3
    feat_bottom = y
    for i, feat in enumerate(FEATURES):
        fx = X0 + i * (col_w + 16)
        fy = y
        d.text((fx, fy), feat["kicker"], font=font(SANSB, 10.5), fill=NAVY)
        fy += 15
        ff = font(SERIFB, 15)
        fy = draw_lines(d, fx, fy, wrap(d, feat["headline"], ff, col_w), ff, 19)
        fy += 3
        bf = font(SERIF, 10.5)
        fy = draw_lines(d, fx, fy, wrap(d, feat["body"], bf, col_w), bf, 14)
        feat_bottom = max(feat_bottom, fy)
        if i:
            d.line([fx - 8, y, fx - 8, feat_bottom], fill=(196, 190, 176), width=1)
    y = feat_bottom + 12
    d.line([X0, y - 5, X1, y - 5], fill=RULE, width=1)

    # ---- sport strip + footer geometry (reserved from the bottom)
    footer_y = H - 40
    sport_items_f = font(SANS, 10.5)
    sport_lead_f = font(SANSB, 10.5)
    sport_lines = []
    for lead, body in SPORT:
        sport_lines += mixed_lines(d, lead, body, sport_lead_f, sport_items_f, CW - 28)
    sport_h = 30 + len(sport_lines) * 14 + 8
    sport_top = footer_y - 12 - sport_h

    # ---- briefs: three flowing columns, auto-fit font size
    brief_top = y
    brief_avail = sport_top - 12 - brief_top
    bcol_w = (CW - 2 * 18) // 3
    chosen = None
    for size in (11, 10.5, 10, 9.5, 9):
        bf = font(SANS, size)
        blf = font(SANSB, size)
        lh = size + 3
        blocks = []  # (kind, payload, height)
        total = 0.0
        for sec, items in SECTIONS:
            hh = 19
            blocks.append(("head", sec, hh))
            total += hh
            for lead, body in items:
                n = len(mixed_lines(d, lead, body, blf, bf, bcol_w))
                bh = n * lh + 4
                blocks.append(("brief", (lead, body), bh))
                total += bh
        target = total / 3
        if target <= brief_avail:
            chosen = (bf, blf, lh, blocks, target)
            break
    if chosen is None:
        raise SystemExit("briefs do not fit")
    bf, blf, lh, blocks, target = chosen

    # Split the block list into three contiguous columns whose tallest
    # column is as short as possible (exhaustive split search; ~44 blocks).
    prefix = [0.0]
    for blk in blocks:
        prefix.append(prefix[-1] + blk[2])
    n = len(blocks)
    best, best_max = (n, n), float("inf")
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            m = max(prefix[i], prefix[j] - prefix[i], prefix[n] - prefix[j])
            if m < best_max:
                best, best_max = (i, j), m
    i, j = best
    columns = [blocks[:i], blocks[i:j], blocks[j:]]

    # Spread any leftover vertical room evenly between the briefs of the
    # tallest column so the briefs block fills its allotted area.
    col_heights = [sum(b[2] for b in c) for c in columns]
    tallest = max(col_heights) if col_heights else 0.0
    briefs_tallest = max((sum(1 for b in c if b[0] == "brief") for c in columns), default=1)
    extra_gap = 0.0
    if tallest and brief_avail > tallest:
        extra_gap = min(6.0, (brief_avail - tallest) / max(1, briefs_tallest))

    head_f = font(SANSB, 12.5)
    for ci, colblocks in enumerate(columns):
        cx = X0 + ci * (bcol_w + 18)
        cy = brief_top
        if ci:
            d.line([cx - 9, brief_top, cx - 9, sport_top - 14], fill=(196, 190, 176), width=1)
        for kind, payload, bh in colblocks:
            if kind == "head":
                d.rectangle([cx, cy + 3, cx + 8, cy + 11], fill=RED)
                d.text((cx + 13, cy), payload, font=head_f, fill=INK)
                d.line([cx, cy + 15, cx + bcol_w, cy + 15], fill=RULE, width=1)
                cy += 19
            else:
                lead, body = payload
                mls = mixed_lines(d, lead, body, blf, bf, bcol_w)
                cy = draw_mixed(d, cx, cy, mls, lh)
                cy += 4 + extra_gap

    # ---- sport strip
    d.rectangle([X0, sport_top, X1, sport_top + sport_h], fill=BAND)
    sp_f = font(SANSB, 13)
    d.text((X0 + 14, sport_top + 8), "SPORT", font=sp_f, fill=(232, 120, 90))
    sy = sport_top + 27
    for lead, body in SPORT:
        mls = mixed_lines(d, lead, body, sport_lead_f, sport_items_f, CW - 28)
        sy = draw_mixed(d, X0 + 14, sy, mls, 14, fill=CREAM)
        sy += 2

    # ---- footer
    d.line([X0, footer_y - 4, X1, footer_y - 4], fill=RULE, width=1)
    foot_f = font(SANS, 10.5)
    fw = textw(d, FOOTER, foot_f)
    if fw > CW:
        foot_f = font(SANS, 9.5)
        fw = textw(d, FOOTER, foot_f)
    d.text(((W - fw) / 2, footer_y + 2), FOOTER, font=foot_f, fill=GREY)

    return img


if __name__ == "__main__":
    build().save("entry.png", format="PNG")
