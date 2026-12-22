import math

# Die Scheine werden als SVG gezeichnet (Farben und Muster angelehnt an die echten Scheine)

EURO_COLORS = {5: ("#d8dcda", "#7d8a85"), 10: ("#f0c4c0", "#c9544d"), 20: ("#c3d9f0", "#3f7fc0"), 50: ("#f8d3b0", "#d9772c"),
               100: ("#cfe8cf", "#4c9a4c"), 200: ("#f4e4a6", "#c9a22a"), 500: ("#d8c6e4", "#7a4f95")}
DOLLAR_COLORS = {1: "#d3e3cb", 5: "#dcd6e4", 10: "#efdcb8", 20: "#d0e4cd", 50: "#e8d0d2", 100: "#d0dfea"}
POUND_COLORS = {5: ("#b7e2df", "#2a9a96"), 10: ("#f6d2a8", "#d9822b"), 20: ("#d8c8ea", "#7a56a8"), 50: ("#f1b9b6", "#c84a45")}


def text(x, y, size, color, content, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="500" fill="{color}" text-anchor="{anchor}">{content}</text>'


def euro(value):
    background, color = EURO_COLORS[value]
    stars = "".join(f'<circle cx="{21 + 6 * math.cos(i * math.pi / 6):.1f}" cy="{16.5 + 6 * math.sin(i * math.pi / 6):.1f}" r="1.2" fill="#f5d03a"/>'
                    for i in range(12))
    circles = "".join(f'<circle cx="122" cy="24" r="{r}" fill="none" stroke="{color}" opacity="{o}"/>' for r, o in ((8, .6), (13, .5), (18, .4)))
    return (f'<rect x=".75" y=".75" width="148.5" height="76.5" rx="4" fill="{background}" stroke="{color}" stroke-width="1.5"/>'
            f'<rect x="8" y="8" width="26" height="17" rx="1.5" fill="#2a4d9b"/>{stars}'
            f'<rect x="44" y="9" width="34" height="3" fill="{color}"/><rect x="44" y="15" width="22" height="2" fill="{color}" opacity=".7"/>'
            f'<path d="M34 78V48A15 15 0 0 1 64 48V78Z" fill="{color}" opacity=".32"/>'
            f'<path d="M42 78V54A7 7 0 0 1 56 54V78Z" fill="{background}"/>{circles}'
            f'<rect x="84" y="0" width="8" height="78" fill="#fff" opacity=".5"/><rect x="86" y="0" width="1.5" height="78" fill="{color}" opacity=".6"/>'
            + text(143, 70, 26 if value >= 100 else 30, color, value, "end"))


def dollar(value):
    background, green = DOLLAR_COLORS[value], "#4f6b53"
    ribbon = '<rect x="100" y="0" width="8" height="78" fill="#5d86b8" opacity=".75"/>' if value == 100 else ""
    return (f'<rect x=".75" y=".75" width="148.5" height="76.5" rx="3" fill="{background}" stroke="{green}" stroke-width="1.5"/>'
            f'<rect x="5" y="5" width="140" height="68" fill="none" stroke="{green}" opacity=".5"/>'
            f'<rect x="48" y="9" width="54" height="3" fill="{green}" opacity=".7"/><rect x="56" y="15" width="38" height="2" fill="{green}" opacity=".5"/>'
            f'<ellipse cx="75" cy="40" rx="17" ry="23" fill="#7f9b83" stroke="{green}"/><circle cx="75" cy="33" r="7" fill="{background}"/>'
            f'<path d="M60 60Q75 43 90 60Z" fill="{background}"/>'
            f'<circle cx="29" cy="40" r="10" fill="none" stroke="{green}"/><circle cx="29" cy="40" r="6" fill="none" stroke="{green}" stroke-dasharray="1.5 1.5"/>'
            f'<circle cx="121" cy="40" r="10" fill="#5f8a66" opacity=".5" stroke="{green}"/>{ribbon}'
            + text(10, 25, 15, "#2f4f35", value) + text(141, 69, 15, "#2f4f35", value, "end"))


def pound(value):
    background, color = POUND_COLORS[value]
    return (f'<rect x=".75" y=".75" width="148.5" height="76.5" rx="4" fill="{background}" stroke="{color}" stroke-width="1.5"/>'
            f'<rect x="44" y="9" width="48" height="3" fill="{color}"/><rect x="44" y="15" width="30" height="2" fill="{color}" opacity=".7"/>'
            f'<rect x="112" y="8" width="24" height="42" rx="3" fill="#fff" opacity=".6" stroke="{color}"/>'
            f'<circle cx="30" cy="22" r="9" fill="#d8b44a"/><circle cx="30" cy="22" r="5" fill="none" stroke="#fff" opacity=".7"/>'
            f'<ellipse cx="68" cy="40" rx="16" ry="22" fill="{color}" opacity=".45"/><circle cx="68" cy="33" r="7" fill="{background}"/>'
            f'<path d="M53 60Q68 43 83 60Z" fill="{background}"/><rect x="100" y="60" width="36" height="2" fill="{color}" opacity=".6"/>'
            + text(10, 70, 22, color, f"£{value}"))


DRAW = {"eur": euro, "usd": dollar, "gbp": pound}


def note_svg(code, value, width, style=""):
    return f'<svg viewBox="0 0 150 78" width="{width}" height="{width * 78 / 150:.0f}" style="display:block;{style}">{DRAW[code](value)}</svg>'


# echte Scheinlängen in mm, damit kleinere Scheine auch kleiner angezeigt werden
LENGTH_MM = {("eur", 5): 120, ("eur", 10): 127, ("eur", 20): 133, ("eur", 50): 140, ("eur", 100): 147, ("eur", 200): 153, ("eur", 500): 160,
             ("gbp", 5): 125, ("gbp", 10): 142, ("gbp", 20): 149, ("gbp", 50): 156,
             # Dollarscheine sind in Wirklichkeit alle gleich groß, hier trotzdem nach Wert gestaffelt
             ("usd", 1): 130, ("usd", 5): 136, ("usd", 10): 142, ("usd", 20): 148, ("usd", 50): 154, ("usd", 100): 160}


STEPS = {2: 20, 3: 15, 4: 12, 5: 9}  # Abstand zwischen den Scheinen in Pixel: je mehr Scheine, desto enger


def stack_html(code, value, count):
    """Scheinstapel: zwei Scheine liegen weit versetzt, ab drei immer enger (höchstens 5 sichtbar), ohne Schein blass."""
    width = round(LENGTH_MM[code, value] * 0.8)
    height = round(width * 78 / 150)
    shown = min(count, 5)
    if count == 0:
        layers = f'<div style="position:absolute;left:0;bottom:0">{note_svg(code, value, width, "opacity:.3")}</div>'
    else:
        layers = "".join(f'<div style="position:absolute;left:0;bottom:{i * STEPS.get(shown, 0)}px">{note_svg(code, value, width)}</div>'
                         for i in range(shown))
    return f'<div style="position:relative;width:{width}px;height:{height + 36}px">{layers}</div>'
