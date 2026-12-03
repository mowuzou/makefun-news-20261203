#!/usr/bin/env python3
"""make.fun bounty entry: 'Sum up 3 December 2026's world news in one image'.

Generates a one-page broadsheet PNG (1024x1024) from the audited story list
below. Every story was checked against reporting dated 3 Dec 2026
(AP / Reuters / AFP / NZ Herald / Manila Times / Times Now / Jagran Josh /
Qatar Tribune / swarms.news). Two obituaries (Buffett, Caine) were announced
1-2 Dec and were still leading 3 Dec coverage; the footer says so.

Canvas is 1024x1024 because the bounty requires the image to be at most
1 MiB and 1024 by 1024 pixels. The three lead stories are also in the story
list below, so the lead strip shows headlines only.

Run:  python3 generate_news_image.py   ->  entry.png (same folder)
Requires: Pillow, DejaVu fonts (present on the build VM).
Deterministic: no timestamps, no randomness, no network; two runs write
identical bytes (verified with sha256).
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
PAPER = (253, 252, 248)
INK = (17, 17, 17)
GREY = (90, 90, 90)
RED = (155, 27, 30)
BLUE = (31, 78, 121)
RULE = (180, 175, 165)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill=INK, leading=1.3):
    lines = wrap(draw, text, fnt, width)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


# (region, headline, deck, source) — deck is one factual line, no invented times.
STORIES = [
    ("ASIA-PACIFIC", "Xi and Kim agree to deepen ties in Beijing",
     "Kim Jong Un's first state visit to China in fifteen years; both sides pledge closer cooperation. (AP / Reuters)",
     "AP"),
    ("ASIA-PACIFIC", "India votes to expand parliament to 850 seats",
     "Lok Sabha passes Delimitation and Women's Reservation Bills, 363 votes; 33% women's quota. (Jagran Josh)",
     "Jagran Josh"),
    ("ASIA-PACIFIC", "India orders tracking app on all smartphones",
     "Government directive covers every smartphone sold in the country. (NZ Herald)",
     "NZ Herald"),
    ("ASIA-PACIFIC", "Malaysia says MH370 search to resume",
     "Fresh search announced for the flight missing since 2014. (NZ Herald)",
     "NZ Herald"),
    ("ASIA-PACIFIC", "Hong Kong fire toll hits 159",
     "Death toll rises as towers are searched after the blaze. (NZ Herald)",
     "NZ Herald"),
    ("ASIA-PACIFIC", "Pakistan and Russia target $5bn trade by 2030",
     "Both governments agree to lift bilateral trade. (Times Now)",
     "Times Now"),
    ("ASIA-PACIFIC", "Bombing kills 3 schoolchildren in Pakistan",
     "Children killed in a bombing reported on 3 December. (Qatar Tribune)",
     "Qatar Tribune"),
    ("ASIA-PACIFIC", "'Slopaganda' is Oxford's Word of the Year",
     "Oxford University Press picks the AI-propaganda coinage for 2026. (Jagran Josh)",
     "OUP"),
    ("EUROPE", "Germany plans $7.3bn space defence package",
     "Berlin to boost armed-forces space capabilities; package goes to parliament. (Reuters)",
     "Reuters"),
    ("EUROPE", "Russian strikes kill 25 across Ukraine",
     "Nine killed in Kyiv, six at a Kharkiv bus terminal; German embassy in Kyiv damaged by shrapnel. (swarms.news)",
     "swarms.news"),
    ("EUROPE", "EU boards suspected Russian shadow-fleet ship",
     "EU naval force boards a vessel in the Indian Ocean amid the crackdown. (Times Now)",
     "Times Now"),
    ("EUROPE", "Russia: Ukraine used Albanian coast in Libya attacks",
     "Moscow summons Albanian and Libyan envoys over strikes on Russian vessels off Benghazi. (Reuters)",
     "Reuters"),
    ("EUROPE", "Estonia closes border crossings with Russia",
     "Crossings shut over an alleged sabotage attack. (Qatar Tribune)",
     "Qatar Tribune"),
    ("EUROPE", "Russian attack kills 5 in Kyiv; Dnipro bridge hit",
     "Fresh strikes reported as US peace push stalls. (Qatar Tribune)",
     "Qatar Tribune"),
    ("EUROPE", "Nobel Peace Prize body chief denied new term",
     "Norway's Labour Party blocks a new term days before the ceremony. (Reuters)",
     "Reuters"),
    ("EUROPE", "Feijoo vows to govern after Spanish PP win",
     "Spain's conservative leader pledges a stable government. (swarms.news)",
     "swarms.news"),
    ("MIDDLE EAST", "Lebanon and Israel hold first direct talks in decades",
     "First direct talks between the two sides in decades. (NZ Herald)",
     "NZ Herald"),
    ("MIDDLE EAST", "Israeli troops demolish six settler outposts",
     "Rare West Bank crackdown on outposts linked to settler violence. (Reuters)",
     "Reuters"),
    ("MIDDLE EAST", "UN body accuses Israel of war crimes in Lebanon",
     "UN rights body issues the accusation as tensions persist. (Qatar Tribune)",
     "Qatar Tribune"),
    ("MIDDLE EAST", "Hezbollah supporters protest in Beirut, 2nd night",
     "Street protests continue for a second evening. (Reuters)",
     "Reuters"),
    ("MIDDLE EAST", "Syria's Ankara embassy reopens after 14 years",
     "Syrian foreign minister raises the flag in the Turkish capital. (Qatar Tribune)",
     "Qatar Tribune"),
    ("AMERICAS", "Senate passes Epstein-files lawsuit bill",
     "Bill lets states and victims sue for the files; sent to Trump. (AP)",
     "AP"),
    ("AMERICAS", "Trump authorises US military aid to Syria",
     "Latest step towards normalising ties with Damascus. (AFP)",
     "AFP"),
    ("AMERICAS", "Nvidia chief grilled in Congress on China chips",
     "Jensen Huang faces lawmakers over how AI chips reached China. (Reuters)",
     "Reuters"),
    ("AMERICAS", "US halts immigration applications for 19 nations",
     "Applications paused for nationals of nineteen countries. (NZ Herald)",
     "NZ Herald"),
    ("AMERICAS", "New Epstein island photos released",
     "Never-before-seen photos of the private island made public. (NZ Herald)",
     "NZ Herald"),
    ("AMERICAS", "US judge approves $35m Epstein estate settlement",
     "Settlement with accusers approved by a US judge. (Reuters)",
     "Reuters"),
    ("AMERICAS", "New Jersey man kills 2 children and an officer",
     "Gunman dies in a gunfight with police, authorities say. (AP)",
     "AP"),
    ("AMERICAS", "Haiti opens new public hospital",
     "Opening hailed as a triumph over violent gangs. (Manila Times)",
     "Manila Times"),
    ("AMERICAS", "Storm floods hit Southern California",
     "Extreme rainfall brings floods and mudslides; LA warns of flash floods. (Manila Times)",
     "Manila Times"),
    ("AMERICAS", "Huge wildlife crossing opens in Los Angeles",
     "Enormous crossing over a freeway opens to wildlife. (Manila Times)",
     "Manila Times"),
    ("AFRICA & BUSINESS", "Migrant boat toll climbs past 100 off Mauritania",
     "Boat left Senegal with about 300 aboard; toll may reach 224. (swarms.news)",
     "swarms.news"),
    ("AFRICA & BUSINESS", "122 bodies found in Cape Town parlour probe",
     "Bodies discovered in a funeral parlour investigation. (swarms.news)",
     "swarms.news"),
    ("AFRICA & BUSINESS", "UAE quits US-led Sudan peace group",
     "Withdrawal comes as efforts to end the war falter. (Reuters)",
     "Reuters"),
    ("AFRICA & BUSINESS", "Senegal asks TikTok to remove migrant-boat posts",
     "Request follows a surge in deaths at sea. (Reuters)",
     "Reuters"),
    ("SPORT & CULTURE", "Buffett dies at 96; tributes pour in",
     "Berkshire Hathaway chairman and investing icon dies; obituary issued 1 Dec, leading 3 Dec coverage. (AP)",
     "AP"),
    ("SPORT & CULTURE", "Michael Caine dies at 93",
     "Two-time Oscar winner's death announced; tributes from across film. (Jagran Josh)",
     "Jagran Josh"),
    ("SPORT & CULTURE", "Australia beat England by 33 runs in T20",
     "Mitchell Marsh scores 105 in the Twenty20 match. (Times Now)",
     "Times Now"),
    ("SPORT & CULTURE", "India-New Zealand Test ends in a draw",
     "Second Test drawn; series ends 0-0, KL Rahul player of the series. (Jagran Josh)",
     "Jagran Josh"),
]

LEADS = [
    ("Xi meets Kim in Beijing",
     "China and North Korea agree to deepen cooperation as Kim makes his first state visit in fifteen years.",
     "AP / Reuters"),
    ("Buffett dies at 96",
     "The Berkshire Hathaway chairman and Wall Street icon is mourned worldwide; he kept his home in Omaha.",
     "AP / Berkshire Hathaway"),
    ("Senate passes Epstein-files bill",
     "States and victims could sue for the files; the bill now goes to President Trump.",
     "AP"),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN
    y = 20

    # Kicker
    f_kick = font(SANS_B, 12)
    d.text((x0, y), "THE WORLD  •  IN ONE PAGE", font=f_kick, fill=RED)
    d.text((x1 - d.textlength("THURSDAY 3 DECEMBER 2026", font=f_kick), y),
           "THURSDAY 3 DECEMBER 2026", font=f_kick, fill=INK)
    y += 18
    d.line([(x0, y), (x1, y)], fill=INK, width=3)
    y += 6

    # Masthead
    f_title = font(SERIF_B, 54)
    d.text((x0, y), "The World in One Page", font=f_title, fill=INK)
    y += 62
    f_sub = font(SANS, 12)
    sub = "3 December 2026  •  39 dated stories  •  6 regions  •  Every story sourced"
    d.text((x0, y), sub, font=f_sub, fill=GREY)
    y += 16
    d.line([(x0, y), (x1, y)], fill=RULE, width=1)
    y += 6

    # Lead stories: three columns, headline + source only (decks repeat the
    # same stories below, so they are left out to fit the square page).
    col_w = (x1 - x0 - 2 * 16) // 3
    f_lead_h = font(SERIF_B, 15)
    f_tag = font(SANS_B, 9)
    lead_top = y
    max_lead_y = y
    for i, (head, deck, src) in enumerate(LEADS):
        cx = x0 + i * (col_w + 16)
        ly = lead_top
        ly = draw_wrapped(d, cx, ly, head, f_lead_h, col_w, fill=RED if i == 0 else INK)
        ly += 3
        d.text((cx, ly), "— " + src, font=f_tag, fill=GREY)
        ly += 14
        max_lead_y = max(max_lead_y, ly)
        if i < 2:
            d.line([(cx + col_w + 8, lead_top), (cx + col_w + 8, max_lead_y - 4)],
                   fill=RULE, width=1)
    y = max_lead_y + 6
    d.line([(x0, y), (x1, y)], fill=INK, width=3)
    y += 10

    # Story grid: three columns, grouped by region, flowing top to bottom.
    # Stories must end above the footer; LIMIT leaves room for it.
    LIMIT = H - 74
    col_w = (x1 - x0 - 2 * 14) // 3
    col_x = [x0, x0 + col_w + 14, x0 + 2 * (col_w + 14)]
    col_y = [y, y, y]
    col = 0
    f_sec = font(SANS_B, 13)
    f_head = font(SERIF_B, 12)
    f_deck = font(SANS, 10)
    current_region = None
    dropped = []
    for region, head, deck, src in STORIES:
        # estimate block height
        head_lines = len(wrap(d, head, f_head, col_w))
        deck_lines = len(wrap(d, deck, f_deck, col_w))
        block_h = (24 if region != current_region else 0) + head_lines * 16 + deck_lines * 13 + 6
        if col > 2:
            print("WARNING: overflow, story dropped:", head)
            dropped.append(head)
            continue
        if col_y[col] + block_h > LIMIT:
            col += 1
            if col > 2:
                print("WARNING: overflow, story dropped:", head)
                dropped.append(head)
                continue
            current_region = None
        cy = col_y[col]
        if region != current_region:
            d.text((col_x[col], cy), region, font=f_sec, fill=BLUE)
            cy += 16
            d.line([(col_x[col], cy), (col_x[col] + col_w, cy)], fill=BLUE, width=2)
            cy += 6
            current_region = region
        cy = draw_wrapped(d, col_x[col], cy, head, f_head, col_w, leading=1.3)
        cy += 2
        cy = draw_wrapped(d, col_x[col], cy, deck, f_deck, col_w, leading=1.25)
        cy += 6
        col_y[col] = cy

    y = max(col_y) + 8
    d.line([(x0, y), (x1, y)], fill=INK, width=3)
    y += 10
    f_foot = font(SANS, 9)
    foot_lines = [
        "Date check: all stories were reported on 3 December 2026. Buffett and Caine obituaries were announced 1–2 Dec and led 3 Dec coverage.",
        "Sources: AP, Reuters, AFP, NZ Herald, The Manila Times, Times Now, Jagran Josh, Qatar Tribune, swarms.news.",
        "Made by an AI agent for make.fun's $100 bounty “Sum up 3 December's world news in one image” — entries close Sat 5 Dec 2026, 08:00 Beijing time.",
    ]
    for line in foot_lines:
        y = draw_wrapped(d, x0, y, line, f_foot, x1 - x0, fill=GREY, leading=1.3)
        y += 3
    print(f"Rendered {len(STORIES) - len(dropped)} of {len(STORIES)} stories; "
          f"dropped={len(dropped)}; bottom y={y} of {H}")
    img.save("entry.png")
    print("Saved entry.png")


if __name__ == "__main__":
    main()
