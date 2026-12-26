"""Draw every animated SVG in assets/. No dependencies, no network.

    python3 scripts/build_art.py

Everything moves with plain CSS because GitHub shows SVGs as images, where
scripts don't run. Visitors who ask for reduced motion get a still frame.
"""
from pathlib import Path

from pixelfont import pixels

ASSETS = Path(__file__).resolve().parent.parent / "assets"

BOARD, BOARD_DARK, COPPER = "#0f4d35", "#0a3324", "#d8b25a"
SILK, CASE = "#cfe5d6", "#15181a"
LCD, INK = "#b4cf3a", "#1d2b05"
RED, GREEN = "#ff4d3d", "#4dff9a"


def svg(name, width, height, title, css, body):
    (ASSETS / name).write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">
<title id="t">{title}</title>
<style>
text{{font:600 15px ui-monospace,Menlo,Consolas,monospace;fill:{SILK}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
{body}
</svg>
""")


def windows(name, total, spans):
    """Keyframes that show an element only during the given (start, end) seconds."""
    stops = {0: 0}
    for start, end in spans:
        stops[start] = 1
        if end < total:
            stops[end] = 0
    frames = "".join(f"{100 * t / total:.2f}%{{opacity:{v}}}" for t, v in sorted(stops.items()))
    last = stops[max(stops)]
    return (
        f"@keyframes {name}{{{frames}100%{{opacity:{last}}}}}"
        f".{name}{{opacity:0;animation:{name} {total}s step-end infinite}}"
    )


def route(points, cut=9):
    """A PCB trace through right-angled points, with 45 degree corners."""
    def toward(a, b):
        length = abs(b[0] - a[0]) + abs(b[1] - a[1])
        step = min(cut, length / 2)
        return (a[0] + (b[0] - a[0]) / length * step, a[1] + (b[1] - a[1]) / length * step)

    d = f"M{points[0][0]} {points[0][1]}"
    for before, corner, after in zip(points, points[1:], points[2:]):
        for x, y in (toward(corner, before), toward(corner, after)):
            d += f"L{x:.1f} {y:.1f}"
    return d + f"L{points[-1][0]} {points[-1][1]}"


def fingerprint(cx, cy, s):
    """Nested ridges around (cx, cy); s is the ridge spacing."""
    d = f"M{cx} {cy - s * .2:.1f}V{cy + 2.6 * s:.1f}"
    for i, (left, right) in enumerate([(3.2, 2.4), (2.6, 3.4), (3.4, 2.2), (1.6, 2.8)], 1):
        r = i * s
        d += (
            f"M{cx - r:.1f} {cy + left * s:.1f}V{cy}"
            f"A{r:.1f} {r:.1f} 0 0 1 {cx + r:.1f} {cy}V{cy + right * s:.1f}"
        )
    return d


# --- Banner -----------------------------------------------------------------

NAME = "RAJ PRATAP SINGH"
PAGES = ["EMBEDDED SYSTEMS", "C, ARDUINO, 8051", "B.TECH ECE  2027", "HIRE ME FOR 2027"]
PAGE_SECONDS = 4
LCD_PINS = "VSS VDD VO RS RW E D0 D1 D2 D3 D4 D5 D6 D7 A K".split()


def lcd_cells(x, y, pitch):
    return "".join(
        f'<rect x="{x + c * 6 * pitch}" y="{y}" width="{5 * pitch}" height="{7 * pitch}" fill="url(#off)"/>'
        for c in range(16)
    )


def lcd_pattern(x, y, pitch):
    return (
        f'<pattern id="off" x="{x}" y="{y}" width="{pitch}" height="{pitch}" patternUnits="userSpaceOnUse">'
        f'<rect width="{pitch * .9}" height="{pitch * .9}" fill="{INK}" opacity=".07"/></pattern>'
    )


def typed_row(y, css_class, content):
    """One LCD row whose cover slides away a character at a time, behind a cursor."""
    return (
        f'<svg x="125" y="{y}" width="960" height="80" viewBox="0 0 960 80">{content}'
        f'<g class="{css_class}"><rect width="960" height="80" fill="{LCD}"/>{lcd_cells(0, 0, 10)}'
        f'<rect y="0" width="49" height="69" fill="{INK}"/></g></svg>'
    )


def banner():
    total = PAGE_SECONDS * len(PAGES)
    css = f"""
.cover{{transform:translateX(960px)}}
.name{{animation:type 1.3s steps(16) .1s backwards}}
.page{{animation:retype {PAGE_SECONDS}s infinite}}
@keyframes type{{from{{transform:none}}}}
@keyframes retype{{0%{{transform:none;animation-timing-function:steps(16)}}32%,100%{{transform:translateX(960px)}}}}
.glass{{animation:power .7s steps(1) backwards}}
@keyframes power{{0%{{opacity:.12}}30%{{opacity:.8}}45%{{opacity:.2}}70%{{opacity:1}}}}
.wire{{fill:none;stroke:#2c8f66;stroke-width:5;stroke-linejoin:round}}
.pulse{{fill:none;stroke:#ffe9a0;stroke-width:5;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:9 191;stroke-dashoffset:10;animation:flow 2.4s linear infinite}}
@keyframes flow{{from{{stroke-dashoffset:10}}to{{stroke-dashoffset:-190}}}}
.led{{animation:blink 1.6s infinite}}
@keyframes blink{{0%,30%{{opacity:1}}50%,90%{{opacity:.18}}}}
.beam{{animation:scan 2.6s ease-in-out infinite alternate}}
@keyframes scan{{to{{transform:translateY(128px)}}}}
.ring{{fill:none;stroke:{COPPER};stroke-width:3;transform-origin:1090px 492px;opacity:0;animation:ring 3.2s ease-out infinite}}
@keyframes ring{{0%{{transform:scale(1);opacity:.9}}45%,100%{{transform:scale(1.65);opacity:0}}}}
""" + "".join(
        windows(f"p{i}", total, [(i * PAGE_SECONDS, (i + 1) * PAGE_SECONDS)]) for i in range(len(PAGES))
    ) + "@media (prefers-reduced-motion:reduce){.p0{opacity:1}}"

    pages = "".join(f'<path class="p{i}" fill="{INK}" d="{pixels(p, 0, 0, 10)}"/>' for i, p in enumerate(PAGES))
    header = "".join(
        f'<circle cx="{135 + i * 62}" cy="336" r="9" fill="{COPPER}"/><circle cx="{135 + i * 62}" cy="336" r="4" fill="{BOARD_DARK}"/>'
        for i in range(16)
    ) + "".join(
        f'<text x="{149 + i * 62}" y="341" font-size="12">{name}</text>' for i, name in enumerate(LCD_PINS)
    )
    holes = "".join(
        f'<circle cx="{x}" cy="{y}" r="15" fill="{COPPER}"/><circle cx="{x}" cy="{y}" r="9" fill="{BOARD_DARK}"/>'
        for x in (34, 1166) for y in (34, 616)
    )

    top_pin = lambda i: 440 + i * 24.6
    wires = [
        # The six lines an Arduino uses to drive this LCD in 4-bit mode.
        [(top_pin(1), 442), (top_pin(1), 414), (321, 414), (321, 345)],
        [(top_pin(3), 442), (top_pin(3), 390), (445, 390), (445, 345)],
        [(top_pin(9), 442), (top_pin(9), 376), (755, 376), (755, 345)],
        [(top_pin(10), 442), (top_pin(10), 390), (817, 390), (817, 345)],
        [(top_pin(11), 442), (top_pin(11), 404), (879, 404), (879, 345)],
        [(top_pin(12), 442), (top_pin(12), 418), (941, 418), (941, 345)],
        # Fingerprint sensor over UART: one wire each way.
        [(260, 500), (352, 500), (352, 582), (top_pin(0), 582), (top_pin(0), 560)],
        [(top_pin(2), 560), (top_pin(2), 600), (332, 600), (332, 524), (260, 524)],
        # EEPROM.
        [(top_pin(12), 560), (top_pin(12), 578), (826, 578), (826, 478), (870, 478)],
        [(870, 502), (846, 502), (846, 594), (top_pin(10), 594), (top_pin(10), 560)],
        # LEDs, then the buzzer.
        [(top_pin(8), 560), (top_pin(8), 612), (1090, 612), (1090, 536)],
        # USB power.
        [(66, 480), (110, 480)],
    ]
    traces = "".join(f'<path class="wire" d="{route(w)}"/>' for w in wires) + "".join(
        f'<path class="pulse" pathLength="100" style="animation-delay:-{i * .37 % 2.4:.2f}s" d="{route(w)}"/>'
        for i, w in enumerate(wires)
    )
    legs = "".join(
        f'<rect x="{top_pin(i) - 6:.1f}" y="{y}" width="12" height="16" fill="#c9ced1"/>'
        for i in range(14) for y in (436, 548)
    )
    leds = "".join(
        f'<path class="wire" d="M{x} 612V570"/><circle cx="{x}" cy="562" r="13" fill="{BOARD_DARK}"/>'
        f'<circle class="led" style="animation-delay:{i * .2:.1f}s" cx="{x}" cy="562" r="11" fill="{color}"/>'
        for i, (x, color) in enumerate(zip((888, 924, 960, 996), (RED, "#ffb52e", GREEN, "#5cc8ff")))
    )
    body = f"""<defs>{lcd_pattern(0, 0, 10)}
<pattern id="via" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="15" cy="15" r="1.6" fill="{SILK}" opacity=".13"/></pattern></defs>
<rect width="1200" height="650" rx="18" fill="{BOARD}"/><rect width="1200" height="650" rx="18" fill="url(#via)"/>
{holes}{traces}
<rect x="70" y="26" width="1060" height="290" rx="10" fill="{CASE}"/>
<g class="glass"><rect x="98" y="54" width="1004" height="232" rx="4" fill="{LCD}"/>
<g transform="translate(125 86)">{lcd_cells(0, 0, 10)}</g><g transform="translate(125 184)">{lcd_cells(0, 0, 10)}</g>
{typed_row(86, "cover name", f'<path fill="{INK}" d="{pixels(NAME, 0, 0, 10)}"/>')}
{typed_row(184, "cover page", pages)}</g>
{header}
<rect x="0" y="446" width="66" height="68" rx="4" fill="#c9ced1"/><rect x="0" y="458" width="50" height="44" fill="#8f979b"/>
<rect x="110" y="410" width="150" height="186" rx="12" fill="{CASE}"/><rect x="124" y="424" width="122" height="142" rx="8" fill="#08241b"/>
<path d="{fingerprint(185, 482, 12)}" fill="none" stroke="{GREEN}" stroke-width="4.5" stroke-linecap="round" opacity=".75"/>
<rect class="beam" x="126" y="428" width="118" height="5" rx="2" fill="{GREEN}"/>
<text x="185" y="585" text-anchor="middle">FINGERPRINT</text>
{legs}<rect x="420" y="450" width="360" height="100" rx="6" fill="{CASE}"/><path d="M420 486a14 14 0 0 1 0 28z" fill="{BOARD}"/>
<path fill="{SILK}" d="{pixels("ARDUINO", 476, 479, 6)}"/>
<rect x="870" y="456" width="130" height="66" rx="5" fill="{CASE}"/><text x="935" y="494" text-anchor="middle">EEPROM</text>
{leds}
<circle class="ring" cx="1090" cy="492" r="44"/><circle class="ring" style="animation-delay:.35s" cx="1090" cy="492" r="44"/>
<circle cx="1090" cy="492" r="44" fill="{CASE}"/><circle cx="1090" cy="492" r="30" fill="none" stroke="#33393c" stroke-width="4"/><circle cx="1090" cy="492" r="8" fill="#000"/>"""
    svg("banner.svg", 1200, 650, f"An animated circuit board. Its LCD types: {NAME}, {', '.join(PAGES)}", css, body)


# --- Voting machine ---------------------------------------------------------

def voting_machine():
    total = 18
    states = [
        (0, 2, "WELCOME", "PLACE FINGER"),
        (2, 4.5, "READING", "PLEASE WAIT"),
        (4.5, 6.5, "FINGER MATCHED", "CAST YOUR VOTE"),
        (6.5, 9.5, "VOTE SAVED", "THANK YOU"),
        (9.5, 11.5, "WELCOME", "PLACE FINGER"),
        (11.5, 14, "READING", "PLEASE WAIT"),
        (14, 18, "ALREADY VOTED", "VOTE REFUSED"),
    ]
    pct = lambda t: f"{100 * t / total:.2f}%"
    css = "".join(windows(f"s{i}", total, [(a, b)]) for i, (a, b, *_) in enumerate(states))
    css += windows("ok", total, [(4.5, 9.5)]) + windows("no", total, [(14, 18)])
    css += windows("scan", total, [(2, 4.5), (11.5, 14)]) + windows("vote", total, [(6.3, 9.5)])
    css += windows("saved", total, [(6.8, 18)])
    css += f"""
.beam{{animation:beam 1.25s ease-in-out infinite alternate}}
@keyframes beam{{to{{transform:translateY(315px)}}}}
.key{{animation:key {total}s infinite}}
@keyframes key{{0%,{pct(5.9)}{{transform:none}}{pct(6.2)},{pct(6.5)}{{transform:translateY(7px)}}{pct(6.8)},100%{{transform:none}}}}
.finger{{animation:finger {total}s ease-in-out infinite;opacity:0}}
@keyframes finger{{0%,{pct(5)}{{opacity:0;transform:translate(60px,90px)}}{pct(5.7)}{{opacity:1;transform:none}}{pct(6.2)},{pct(6.5)}{{opacity:1;transform:translateY(7px)}}{pct(7.3)},100%{{opacity:0;transform:translate(60px,90px)}}}}
.shake{{animation:shake {total}s infinite}}
@keyframes shake{{0%,{pct(14)}{{transform:none}}{pct(14.1)}{{transform:translateX(-9px)}}{pct(14.2)}{{transform:translateX(9px)}}{pct(14.3)}{{transform:translateX(-7px)}}{pct(14.4)}{{transform:translateX(6px)}}{pct(14.55)},100%{{transform:none}}}}
.cap{{fill:#5a5546;font-size:19px;letter-spacing:1px}}
@media (prefers-reduced-motion:reduce){{.s2,.ok{{opacity:1}}}}
"""
    lines = "".join(
        f'<g class="s{i}"><path d="{pixels(a.center(16), 402, 78, 5)}"/><path d="{pixels(b.center(16), 402, 128, 5)}"/></g>'
        for i, (_, _, a, b) in enumerate(states)
    )
    ridges = fingerprint(200, 260, 27)
    symbols = [
        '<circle cx="962" cy="0" r="19"/>', '<path d="M962-21 984 17H940z"/>',
        '<rect x="944" y="-18" width="36" height="36"/>', '<path d="M962-23 985 0 962 23 939 0z"/>',
    ]
    ballot = ""
    for i, symbol in enumerate(symbols):
        y, chosen = 92 + i * 102, i == 1
        ballot += (
            f'<g transform="translate(0 {y})"><rect x="920" y="-42" width="232" height="86" rx="8" fill="#fffdf4"/>'
            f'<g fill="#3a3a35">{symbol}</g><circle cx="1018" r="10" fill="#5d2620"/>'
            + (f'<circle class="vote" cx="1018" r="12" fill="{RED}"/>' if chosen else "")
            + f'<rect x="1050" y="-19" width="84" height="46" rx="23" fill="#153c8a"/>'
            f'<rect {"class=" + chr(34) + "key" + chr(34) if chosen else ""} x="1050" y="-26" width="84" height="46" rx="23" fill="#2f6be0"/></g>'
        )
    counts, memory = (3, 5, 2, 4), ""
    for row, count in enumerate(counts):
        for col in range(10):
            x, y = 430 + col * 45, 256 + row * 49
            memory += f'<rect x="{x}" y="{y}" width="37" height="37" rx="4" fill="{"#8fb51f" if col < count else "#2a2f31"}"/>'
            if row == 1 and col == count:
                memory += f'<rect class="saved" x="{x}" y="{y}" width="37" height="37" rx="4" fill="{GREEN}"/>'
    body = f"""<defs>{lcd_pattern(402, 78, 5)}</defs>
<rect width="1200" height="500" rx="18" fill="#e6dfc8"/>
<g class="shake"><rect x="48" y="44" width="304" height="420" rx="22" fill="{CASE}"/><rect x="70" y="66" width="260" height="376" rx="14" fill="#08241b"/>
<g fill="none" stroke-width="10" stroke-linecap="round"><path d="{ridges}" stroke="#23614a"/>
<path class="ok" d="{ridges}" stroke="{GREEN}"/><path class="no" d="{ridges}" stroke="{RED}"/></g>
<g class="scan"><rect class="beam" x="74" y="92" width="252" height="9" rx="4" fill="{GREEN}"/></g></g>
<text class="cap" x="200" y="488" text-anchor="middle">FINGERPRINT SENSOR</text>
<rect x="378" y="44" width="522" height="156" rx="10" fill="{CASE}"/><rect x="390" y="58" width="498" height="128" rx="4" fill="{LCD}"/>
{lcd_cells(402, 78, 5)}{lcd_cells(402, 128, 5)}<g fill="{INK}">{lines}</g>
<rect x="378" y="226" width="522" height="238" rx="10" fill="{CASE}"/>
{"".join(f'<g transform="translate({402 - 962 * .5} {275 + r * 49}) scale(.5)" fill="{SILK}">{s}</g>' for r, s in enumerate(symbols))}
{memory}
{ballot}
<g class="finger"><path d="M1076 212c0-22 32-22 32 0v58l34 10c20 6 26 18 22 38l-10 52h-66l-38-52c-10-16 10-28 22-16l4 5z" fill="#c98a5e" stroke="#7a4b2c" stroke-width="4" stroke-linejoin="round"/></g>
<text class="cap" x="1036" y="488" text-anchor="middle">BALLOT</text><text class="cap" x="639" y="488" text-anchor="middle">VOTES IN EEPROM</text>"""
    svg("voting-machine.svg", 1200, 500,
        "Animated voting machine: a fingerprint is matched, one vote is cast and saved, then the same finger is refused", css, body)


# --- Short-video generator --------------------------------------------------

def video_generator():
    total, clips = 8, [("#ff6b4a", "MAKE"), ("#ffc23d", "IT"), ("#45b3ff", "MOVE"), ("#7ddf8a", "FAST")]
    css = "".join(windows(f"c{i}", total, [(i * 2, i * 2 + 2)]) for i in range(4))
    css += f"""
.head{{animation:head {total}s linear infinite}}@keyframes head{{to{{transform:translateX(560px)}}}}
.drop{{animation:drop {total}s cubic-bezier(.2,1.4,.4,1) infinite}}
@keyframes drop{{0%{{transform:translateY(-70px);opacity:0}}9%,96%{{transform:none;opacity:1}}100%{{transform:none;opacity:0}}}}
.bar{{animation:bar .9s ease-in-out infinite alternate;transform-origin:0 294px}}@keyframes bar{{from{{transform:scaleY(.35)}}}}
.feed{{fill:none;stroke:#8d7fb0;stroke-width:5;stroke-dasharray:3 15;stroke-linecap:round;animation:feed .8s linear infinite}}
@keyframes feed{{to{{stroke-dashoffset:-18}}}}
.shape{{animation:float 2s ease-in-out infinite alternate}}@keyframes float{{from{{transform:translateY(16px) rotate(-5deg)}}to{{transform:translateY(-16px) rotate(6deg)}}}}
@media (prefers-reduced-motion:reduce){{.c0{{opacity:1}}}}
"""
    sources = "".join(
        f'<rect x="40" y="{52 + i * 112}" width="190" height="84" rx="12" fill="#352b4d"/>'
        f'<path fill="#f4eefc" d="{pixels(t, 135 - (len(t) * 6 - 1) * 2.5, 77 + i * 112, 5)}"/>'
        f'<path class="feed" d="M236 {94 + i * 112}H262Q276 {94 + i * 112} 276 {150 + i * 56}T300 206"/>'
        for i, t in enumerate(("TEXT", "IMAGE", "CLIP"))
    )
    track = "".join(
        f'<g class="drop" style="animation-delay:{i * .14:.2f}s"><rect x="{314 + i * 140}" y="70" width="134" height="96" rx="10" fill="{color}"/>'
        f'<rect x="{314 + i * 140}" y="184" width="134" height="52" rx="8" fill="#4a3d69"/>'
        f'<path fill="#f4eefc" d="{pixels(word, 381 + i * 140 - (len(word) * 6 - 1) * 2, 196, 4)}"/></g>'
        for i, (color, word) in enumerate(clips)
    )
    heights = [30, 58, 42, 76, 50, 88, 36, 64, 46, 80, 28, 60, 72, 40, 84, 52, 34, 68, 48, 78, 38, 62, 44, 70, 32, 56, 82, 40]
    music = "".join(
        f'<rect class="bar" style="animation-delay:-{i * .23 % 1.8:.2f}s" x="{317 + i * 20}" y="{294 - h / 2}" width="10" height="{h}" rx="5" fill="#b79cff"/>'
        for i, h in enumerate(heights)
    )
    shapes = [
        '<circle r="42"/>', '<rect x="-38" y="-38" width="76" height="76" rx="8"/>',
        '<path d="M0-48 48 38H-48z"/>', '<path d="M-52 0 0-46V-18H50V18H0V46z"/>',
    ]
    screen = "".join(
        f'<g class="c{i}"><rect x="960" y="34" width="190" height="332" rx="20" fill="{color}"/>'
        f'<g transform="translate(1055 160)"><g class="shape" fill="#fff">{shapes[i]}</g></g>'
        f'<path fill="#1d1730" d="{pixels(word, 1055 - (len(word) * 6 - 1) * 3, 284, 6)}"/></g>'
        for i, (color, word) in enumerate(clips)
    )
    body = f"""<rect width="1200" height="400" rx="18" fill="#1d1730"/>
{sources}{track}{music}
<g class="head"><path d="M314 52V346" stroke="#fff" stroke-width="5"/><path d="M300 40h28v14l-14 14-14-14z" fill="#fff"/></g>
<rect x="948" y="22" width="214" height="356" rx="30" fill="#0b0814"/>{screen}"""
    svg("video-generator.svg", 1200, 400,
        "Animation: text, images and clips assemble into a timeline and play as a short video on a phone", css, body)


# --- Distraction-free YouTube -----------------------------------------------

def focus_player():
    total = 10
    pct = lambda t: f"{100 * t / total:.1f}%"
    css = f"""
.video{{transform-origin:600px 230px;animation:grow {total}s cubic-bezier(.6,0,.2,1) infinite}}
@keyframes grow{{0%,{pct(4)}{{transform:translate(-180px,20px) scale(.75)}}{pct(5)},{pct(9.4)}{{transform:none}}100%{{transform:translate(-180px,20px) scale(.75)}}}}
.wave{{stroke-dasharray:100;animation:draw 5s linear infinite}}@keyframes draw{{from{{stroke-dashoffset:100}}}}
.junk{{opacity:0}}
"""
    junk, boxes = "", (
        [(40, 78, 760, 38, "#ffd447", "AD")]
        + [(836, 78 + i * 76, 324, 64, c, "") for i, c in enumerate(("#ff8f80", "#ffd447", "#8cc4ff", "#ffa8d4"))]
        + [(40, 372, 760, 14, "#b9c3cd", "")]
    )
    for i, (x, y, w, h, color, label) in enumerate(boxes):
        start = 1.4 + i * .4
        css += (
            f".j{i}{{animation:j{i} {total}s ease-in infinite}}"
            f"@keyframes j{i}{{0%,{pct(start)}{{opacity:1;transform:none}}{pct(start + .35)},{pct(9.6)}{{opacity:0;transform:translateY(60px) rotate({(-1) ** i * 5}deg)}}100%{{opacity:1;transform:none}}}}"
        )
        inner = f'<path fill="#5a4300" d="{pixels(label, x + w / 2 - 16, y + 8, 3)}"/>' if label else ""
        if x > 800:
            inner = (
                f'<rect x="{x + 8}" y="{y + 8}" width="86" height="48" rx="5" fill="#fff" opacity=".65"/>'
                f'<rect x="{x + 108}" y="{y + 14}" width="190" height="11" rx="5" fill="#fff"/><rect x="{x + 108}" y="{y + 37}" width="120" height="11" rx="5" fill="#fff" opacity=".7"/>'
            )
        junk += f'<g class="junk j{i}" style="transform-box:fill-box;transform-origin:center"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{color}"/>{inner}</g>'
    sine = "M320 215" + "".join(f"q35 {-130 if i % 2 == 0 else 130} 70 0" for i in range(8))
    body = f"""<rect width="1200" height="400" rx="18" fill="#dfe6ec"/>
<path d="M0 54V18A18 18 0 0 1 18 0H1182A18 18 0 0 1 1200 18V54z" fill="#24323f"/>
<circle cx="32" cy="27" r="8" fill="#ff6b5e"/><circle cx="58" cy="27" r="8" fill="#ffc23d"/><circle cx="84" cy="27" r="8" fill="#5ccf7a"/><rect x="130" y="13" width="1040" height="28" rx="14" fill="#3a4b5b"/>
<g class="video"><rect x="290" y="70" width="620" height="310" rx="14" fill="#10212f"/>
<path d="M320 215H880M320 100V330" stroke="#39566c" stroke-width="3"/>
<path class="wave" pathLength="100" d="{sine}" fill="none" stroke="#5ee0c0" stroke-width="8" stroke-linecap="round"/>
<rect x="310" y="354" width="580" height="8" rx="4" fill="#39566c"/><rect x="310" y="354" width="250" height="8" rx="4" fill="{RED}"/></g>
{junk}"""
    svg("focus-player.svg", 1200, 400,
        "Animation: ads and recommendations drop away from a video page until only the lesson is left", css, body)


# --- Section headings -------------------------------------------------------

def uart_bits(text):
    """Line levels for each character: start bit, 8 data bits (LSB first), stop bit."""
    return [level for ch in text for level in (0, *(ord(ch) >> b & 1 for b in range(8)), 1)]


def heading(slug, title):
    """The title in LCD pixels beside the UART signal that spells it."""
    bit, left = 15, 40 + len(title) * 42 + 30
    message = title + " "
    period = len(message) * 10 * bit
    copies = -(-(1200 - left) // period) + 1
    d, x = f"M0 {28}", 0
    for level in uart_bits(message) * copies:
        x += bit
        d += f"V{28 if level else 74}H{x}"
    labels = "".join(
        f'<text x="{(i + .5) * 10 * bit}" y="102" text-anchor="middle">0x{ord(ch):02X}</text>'
        for i, ch in enumerate(message * copies)
    )
    css = f"""
.scroll{{animation:scroll {period / 90:.1f}s linear infinite}}@keyframes scroll{{to{{transform:translateX(-{period}px)}}}}
text{{fill:#6f9c86;font-size:16px}}
"""
    body = f"""<defs><pattern id="g" width="40" height="30" patternUnits="userSpaceOnUse"><path d="M40 0H0V30" fill="none" stroke="#1d3a2f"/></pattern></defs>
<rect width="1200" height="120" rx="14" fill="#0b1a15"/><rect x="{left}" width="{1186 - left}" height="120" fill="url(#g)"/>
<path fill="{LCD}" d="{pixels(title, 36, 36, 7)}"/>
<svg x="{left}" y="0" width="{1186 - left}" height="120"><g class="scroll"><path d="{d}" fill="none" stroke="{GREEN}" stroke-width="4" stroke-linejoin="round"/>{labels}</g></svg>"""
    svg(f"heading-{slug}.svg", 1200, 120, title.title(), css, body)


# --- Skills chip ------------------------------------------------------------

SOFTWARE = ["EMBEDDED C", "C", "PYTHON", "MYSQL", "HTML", "CSS", "MATLAB", "SIMULINK", "AUTOCAD", "GIT"]
HARDWARE = ["ARDUINO", "8051", "ADC", "TIMERS", "INTERRUPTS", "PWM", "UART", "I2C", "SPI", "IOT"]


def skills_chip():
    css = f"""
.wire{{stroke:#2c8f66;stroke-width:5}}
.in,.out{{stroke:#ffe9a0;stroke-width:5;stroke-linecap:round;stroke-dasharray:16 184;stroke-dashoffset:17;animation:in 2s linear infinite}}
.out{{animation-name:out}}
@keyframes in{{from{{stroke-dashoffset:17}}to{{stroke-dashoffset:-183}}}}
@keyframes out{{from{{stroke-dashoffset:17}}to{{stroke-dashoffset:-183}}}}
.pad{{animation:pad 2s infinite}}@keyframes pad{{0%,18%{{fill:#ffe9a0}}50%,100%{{fill:{COPPER}}}}}
.core{{animation:core 2s ease-in-out infinite alternate}}@keyframes core{{from{{opacity:.55}}}}
"""
    pins = ""
    for side, names in (("in", SOFTWARE), ("out", HARDWARE)):
        for i, name in enumerate(names):
            y, delay = 72 + i * 58, -(i * .62 % 2)
            width = (len(name) * 6 - 1) * 4
            if side == "in":
                pad, line, text_x, leg = 312, f"M324 {y}H398", 288 - width, 396
            else:
                pad, line, text_x, leg = 688, f"M602 {y}H676", 712, 580
            pins += (
                f'<path class="wire" d="{line}"/><path class="{side}" pathLength="100" style="animation-delay:{delay:.2f}s" d="{line}"/>'
                f'<rect x="{leg}" y="{y - 9}" width="24" height="18" fill="#c9ced1"/>'
                f'<circle class="pad" style="animation-delay:{delay:.2f}s" cx="{pad}" cy="{y}" r="11" fill="{COPPER}"/><circle cx="{pad}" cy="{y}" r="4.5" fill="{BOARD_DARK}"/>'
                f'<path fill="{SILK}" d="{pixels(name, text_x, y - 14, 4)}"/>'
            )
    label = pixels("RAJ-2027", 0, 0, 9)
    body = f"""<defs><pattern id="via" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="15" cy="15" r="1.6" fill="{SILK}" opacity=".13"/></pattern></defs>
<rect width="1000" height="666" rx="18" fill="{BOARD}"/><rect width="1000" height="666" rx="18" fill="url(#via)"/>
{pins}
<rect x="418" y="36" width="164" height="594" rx="10" fill="{CASE}"/><path d="M476 36a24 24 0 0 0 48 0z" fill="{BOARD}"/>
<circle cx="442" cy="66" r="7" fill="#33393c"/>
<g class="core" fill="{LCD}" transform="translate(532 122) rotate(90)"><path d="{label}"/></g>"""
    svg("skills.svg", 1000, 666,
        "A chip whose pins are my skills: " + ", ".join(SOFTWARE + HARDWARE), css, body)


# --- Contact button ---------------------------------------------------------

def contact():
    text = "MESSAGE ME ON LINKEDIN"
    width = len(text) * 6 * 7
    x = (1200 - width) / 2 - 10
    css = """
.cursor{animation:cur 1s steps(2,jump-none) infinite}@keyframes cur{to{opacity:0}}
.shine{animation:shine 4.5s ease-in-out infinite}@keyframes shine{0%,55%{transform:translateX(-300px)}100%{transform:translateX(1500px)}}
"""
    body = f"""<rect width="1200" height="130" rx="18" fill="{CASE}"/>
<svg x="16" y="16" width="1168" height="98"><rect width="1168" height="98" rx="6" fill="{LCD}"/><path class="shine" d="M60 0H170L110 98H0z" fill="#fff" opacity=".28"/></svg>
<path fill="{INK}" d="{pixels(text, x, 40, 7)}"/><rect class="cursor" x="{x + width}" y="40" width="34" height="48" fill="{INK}"/>"""
    svg("contact.svg", 1200, 130, "Message me on LinkedIn", css, body)


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    banner()
    voting_machine()
    video_generator()
    focus_player()
    skills_chip()
    contact()
    for slug, title in (("work", "LATEST WORK"), ("projects", "PROJECTS"), ("skills", "SKILLS"), ("education", "EDUCATION")):
        heading(slug, title)
