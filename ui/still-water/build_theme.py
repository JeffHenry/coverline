"""Build the Still Water theme stylesheet for Coverline.

Source of truth: docs/still-water-theme-guide.pdf (pages 3-10).

FileMaker theme CSS has no cascade: every selector is one slot keyed by
(object type[.style], state, component). A named style is a complete copy of
its object type's slots. So this script:

  1. parses the Apex Blue stylesheet (read with `read:theme`, saved to
     ops/theme/apex-blue.css) and keeps only its base (unnamed) slots,
  2. overrides those base slots with the Still Water defaults,
  3. builds each Still Water named style as a copy of its object type's base
     slots plus that style's overrides,
  4. writes ui/still-water/still-water.css and an ops/theme op file.

Run:  python ui/still-water/build_theme.py [create|update] [--lab]
"""
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APEX = ROOT / "ops" / "theme" / "apex-blue.css"
OUT_CSS = ROOT / "ui" / "still-water" / "still-water.css"
OUT_OPS = ROOT / "ops" / "theme"

# --- Colour roles (guide p. 3) ------------------------------------------------
C = {
    "window": "#F2F4F4", "surface": "#FFFFFF", "raised": "#F7F9F9",
    "sunken": "#EDF1F1", "border": "#DAE0E1", "ctlBorder": "#839095",
    "text": "#1A2529", "text2": "#46565C", "muted": "#5B6A6F",
    "accent": "#0D5C75", "accentHover": "#0A4B60", "accentPressed": "#083A4B",
    "tint": "#E4F0F4", "tintPressed": "#CFE3EA", "focus": "#0A7FB0",
    "danger": "#A8261C", "dangerHover": "#FBE9E7",
    "disabledText": "#7B888C", "disabledFill": "#E3E8E9",
    "navFill": "#E6EBEC", "navLine": "#D2DADB", "navText": "#3B4A50",
    "navHover": "#DAE2E3", "navActiveText": "#0A4B60",
    "internal": "#F0F2EC", "locked": "#F2F4F4",
    "aiFill": "#EFEDF8", "aiText": "#443A7A", "aiBorder": "#CFC9E8",
    "hoverBorder": "#46565C",
    # Accent at 6% and 12%: a row-link tint that lets the row's text show through.
    "rowHover": "rgba(5.098%,36.0784%,45.8824%,0.06)", "rowPressed": "rgba(5.098%,36.0784%,45.8824%,0.12)",
    "none": "transparent",
}

# --- Type (guide p. 5) ---------------------------------------------------------
# FileMaker has no 600 weight: semibold is its own family. -fm-font-family()
# holds exactly one typeface (display name, PostScript name); a fallback list is
# collapsed to its last pair. Segoe UI is the Windows system face; on macOS,
# FileMaker substitutes a missing font (to be checked on a Mac).
REG = "-fm-font-family(Segoe UI,SegoeUI)"
SEMI = "-fm-font-family(Segoe UI Semibold,SegoeUI-Semibold)"


def font(size, line, semi=False, color="text", align=None):
    d = {"font-family": SEMI if semi else REG, "font-size": f"{size}pt",
         "line-height": f"{line}pt", "color": C[color]}
    if align:
        d["text-align"] = align
    return d


def border(color, width=1, sides="trbl"):
    names = {"t": "top", "r": "right", "b": "bottom", "l": "left"}
    d = {}
    for k, side in names.items():
        on = k in sides
        d[f"border-{side}-style"] = "solid" if on else "none"
        d[f"border-{side}-width"] = f"{width if on else 0}pt"
        d[f"border-{side}-color"] = C[color] if on else "transparent"
    return d


def radius(r):
    return {f"border-{c}-radius": f"{r}pt {r}pt"
            for c in ("top-left", "top-right", "bottom-right", "bottom-left")}


def pad(t, r=None, b=None, l=None):
    r = t if r is None else r
    b = t if b is None else b
    l = r if l is None else l
    return {"padding-top": f"{t}pt", "padding-right": f"{r}pt",
            "padding-bottom": f"{b}pt", "padding-left": f"{l}pt"}


def inset(t, r=None, b=None, l=None):
    """A field's Inspector padding: stored as margin on its .text part."""
    return {k.replace("padding", "margin"): v for k, v in pad(t, r, b, l).items()}


def fill(color):
    return {"background-image": "none", "background-color": C.get(color, color)}


GLOW = {"box-shadow": f"0pt 0pt 4pt 0pt {C['focus']}"}
NOGLOW = {"box-shadow": "none"}
FOCUS = {**border("focus"), **GLOW}


def merge(*ds):
    out = {}
    for d in ds:
        out.update(d)
    return out


# --- Parse Apex ------------------------------------------------------------------
SEL = re.compile(r"^([a-z_0-9]+)(?:\.([A-Za-z0-9_-]+))?:([a-z]+) \.([a-z_]+)$")


def parse(css):
    slots = {}
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        sel = sel.strip().split("\n")[-1].strip()
        m = SEL.match(sel)
        if not m or m.group(2):          # keep base slots only
            continue
        obj, _, state, comp = m.groups()
        props = {}
        for decl in body.split(";"):
            if ":" in decl:
                k, v = decl.split(":", 1)
                props[k.strip()] = v.strip()
        slots[(obj, state, comp)] = props
    return slots


base = parse(APEX.read_text(encoding="utf-8"))


def over(obj, state, comp, props):
    base.setdefault((obj, state, comp), {}).update(props)


# --- Base defaults (what a new object looks like) ---------------------------------
over("layout_background", "normal", "self", fill("window"))
over("body", "normal", "self", fill("window"))
over("top_nav_part", "normal", "self", merge(fill("navFill"), border("navLine", 1, "b")))
over("header", "normal", "self", merge(fill("surface"), border("border", 1, "b")))

# Fields: f-edit look for edit box, drop-down, calendar, pop-up.
FIELD_N = merge(fill("surface"), border("ctlBorder"), radius(5), font(13, 18), NOGLOW,
                {"-fm-text-vertical-align": "center"})
for obj in ("edit_box", "drop_down", "calendar", "pop_up", "text_area"):
    over(obj, "normal", "self", FIELD_N)
    over(obj, "hover", "self", border("hoverBorder"))
    over(obj, "focus", "self", FOCUS)
    over(obj, "placeholder", "self", {"color": C["muted"]})
    over(obj, "normal", "text", inset(4, 8))
for obj in ("drop_down", "calendar", "pop_up"):
    over(obj, "normal", "icon", {"width": "24pt", "-fm-icon-color": C["text2"]})
    over(obj, "focus", "icon", {"-fm-icon-color": C["text2"]})
    over(obj, "normal", "text", {"right": "24pt"})
over("field", "normal", "self", NOGLOW)

# Buttons: btn-secondary is the default.
BTN_N = merge(fill("surface"), border("ctlBorder"), radius(6), font(13, 18, True, "accent", "center"),
              NOGLOW, {"-fm-text-vertical-align": "center"})
over("button", "normal", "self", BTN_N)
over("button", "hover", "self", merge(fill("tint"), border("accent")))
over("button", "pressed", "self", merge(fill("tintPressed"), border("accent")))
over("button", "focus", "self", FOCUS)
over("button", "normal", "inner_border", pad(0, 12))  # no vertical padding: text centres itself, and icons need the room
over("button", "normal", "icon", {"-fm-icon-color": C["accent"], "-fm-icon-padding": "6pt"})

# Text: t-body is the default.
over("text_box", "normal", "self", merge(font(13, 18), {"-fm-text-vertical-align": "top"}))

# Shapes, lines.
over("rectangle", "normal", "self", merge(fill("surface"), border("border")))
over("rounded", "normal", "self", merge(fill("surface"), border("border"), radius(8)))
over("line", "normal", "self", {"border-top-color": C["border"], "border-top-width": "1pt"})

# Portal rows (row, row-alt, row-on).
# Portal rows carry no divider: FileMaker draws a row border in empty rows too, so each portal
# row holds its own 1 pt "line" object, hidden when the row has no record.
over("portal", "normal", "self", merge(fill("none"), border("border", 1, ""), {"font-family": REG}))
over("portal", "normal", "row", merge(fill("surface"), border("border", 1, "")))
over("portal", "normal", "row_alt", merge(fill("raised"), border("border", 1, "")))
over("portal", "normal", "row_active", merge(fill("tint"), border("border", 1, "")))
over("portal", "normal", "scrollbar_track", {"width": "12pt"})
over("portal", "normal", "contents", {"right": "12pt"})

# Popover ("Read all"): white card, 1-pt border, no shadow.
over("popover", "normal", "self", merge(fill("surface"), border("border"), radius(8), NOGLOW,
                                        font(14, 20, color="text")))
over("popover", "normal", "contents", fill("surface"))

# Slide control: no dots, transparent.
over("dot_control", "normal", "self", merge(fill("none"), border("border", 0, "")))
over("dot_control", "normal", "contents", merge(fill("none"), border("border", 0, ""), {"bottom": "0pt"}))

# Button bar segments: the tab look is the default.
over("button_bar", "normal", "self", merge(fill("none"), border("border", 1, "")))
over("button_bar", "normal", "button_bar_divider", border("border", 0, ""))
over("button_bar_segment", "normal", "self",
     merge(fill("none"), border("border", 2, ""), radius(0), font(13, 18, True, "text2", "center")))
over("button_bar_segment", "hover", "self", merge(fill("raised"), {"color": C["text"]}))
over("button_bar_segment", "pressed", "self", fill("tintPressed"))
over("button_bar_segment", "checked", "self",
     merge(fill("none"), {"color": C["accent"]}, border("accent", 2, "b")))
over("button_bar_segment", "focus", "inner_border", NOGLOW)
over("button_bar_segment", "normal", "icon", {"-fm-icon-color": C["text2"]})
over("button_bar_segment", "checked", "icon", {"-fm-icon-color": C["accent"]})


# --- Named styles ---------------------------------------------------------------
STYLES = []          # (obj, name, {(state, comp): props})


def style(obj, name, **states):
    """states: normal=..., hover=..., or normal__text=... for a component."""
    o = {}
    for key, props in states.items():
        state, _, comp = key.partition("__")
        o[(state, comp or "self")] = props
    STYLES.append((obj, name, o))


T = "text_box"
style(T, "t-title", normal=font(20, 28, True))
style(T, "t-number", normal=font(20, 28, False, "muted"))
style(T, "t-head", normal=font(14, 20, True))
style(T, "t-big", normal=font(22, 30, True))
style(T, "t-mid", normal=font(16, 22, True))
style(T, "t-body", normal=font(13, 18))
style(T, "t-strong", normal=font(13, 18, True))
style(T, "t-second", normal=font(13, 18, False, "text2"))
style(T, "t-read", normal=font(14, 20))
style(T, "t-label", normal=font(12, 16, False, "muted"))
style(T, "pill", normal=merge(font(12, 16, True, "text", "center"), radius(13),
                              {"-fm-text-vertical-align": "center"}))
style(T, "initials", normal=merge(font(11, 16, True, "accent", "center"), fill("tint"), radius(12),
                                  {"-fm-text-vertical-align": "center"}))
style(T, "notice", normal=merge(font(13, 18, False, "text2"), fill("raised"), border("border"), radius(5),
                                {"-fm-text-vertical-align": "center"}), normal__inner_border=pad(8, 12))
style(T, "ai-banner", normal=merge(font(13, 18, False, "aiText"), fill("aiFill"), border("aiBorder"), radius(5),
                                   {"-fm-text-vertical-align": "center"}), normal__inner_border=pad(8, 12))
style(T, "meter-step", normal=merge(fill("sunken"), radius(2), font(1, 1)))

E = "edit_box"
BORDERLESS = merge(fill("none"), border("border", 1, ""))
style(E, "f-edit", normal=FIELD_N, hover=border("hoverBorder"), focus=FOCUS)
style(E, "f-title", normal=merge(FIELD_N, BORDERLESS, font(20, 28, True)), hover=border("ctlBorder"), focus=FOCUS,
      normal__text=inset(0, 8))
style(E, "f-read", normal=merge(FIELD_N, BORDERLESS, font(14, 20), {"-fm-text-vertical-align": "top"}),
      hover=border("ctlBorder"), focus=FOCUS, normal__text=inset(3, 8, 8))
style(E, "f-long", normal=merge(FIELD_N, font(14, 20), {"-fm-text-vertical-align": "top"}),
      hover=border("hoverBorder"), focus=FOCUS, normal__text=inset(10, 12, 12))
style(E, "f-ro", normal=merge(FIELD_N, BORDERLESS), hover=BORDERLESS, focus=BORDERLESS, normal__text=inset(4, 0))

P = "pop_up"
style(P, "p-pill", normal=merge(FIELD_N, border("border", 1, ""), radius(13), font(12, 16, True, "text")),
      hover=border("border", 1, ""), focus=FOCUS, normal__text=inset(4, 10), normal__icon={"width": "20pt"})
style(P, "p-primary", normal=merge(FIELD_N, fill("accent"), border("accent"), radius(6), font(13, 18, True, "surface")),
      hover=merge(fill("accentHover"), border("accentHover")), focus=merge(fill("accent"), FOCUS),
      placeholder={"color": C["surface"]}, normal__icon={"-fm-icon-color": C["surface"]},
      focus__icon={"-fm-icon-color": C["surface"]}, normal__text=inset(4, 12))

B = "button"
style(B, "btn-primary", normal=merge(BTN_N, fill("accent"), border("accent"), {"color": C["surface"]}),
      hover=merge(fill("accentHover"), border("accentHover")),
      pressed=merge(fill("accentPressed"), border("accentPressed")), focus=merge(fill("accent"), FOCUS),
      normal__icon={"-fm-icon-color": C["surface"]})
# btn-secondary padding 6 and btn-link's centring and padding 2 were set by the developer in Pro (2027-01-02).
style(B, "btn-secondary", normal=BTN_N, normal__inner_border=pad(0, 6), hover=merge(fill("tint"), border("accent")),
      pressed=merge(fill("tintPressed"), border("accent")), focus=FOCUS)
style(B, "btn-quiet", normal=merge(BTN_N, fill("none"), border("border", 1, "")),
      hover=fill("tint"), pressed=fill("tintPressed"), focus=FOCUS, normal__inner_border=pad(0, 8))
style(B, "btn-danger", normal=merge(BTN_N, border("danger"), {"color": C["danger"]}),
      hover=fill("dangerHover"), pressed=merge(fill("danger"), {"color": C["surface"]}), focus=FOCUS,
      normal__icon={"-fm-icon-color": C["danger"]}, pressed__icon={"-fm-icon-color": C["surface"]})
style(B, "btn-small", normal=merge(BTN_N, font(12, 16, True, "accent", "center")),
      hover=merge(fill("tint"), border("accent")), pressed=merge(fill("tintPressed"), border("accent")),
      focus=FOCUS, normal__inner_border=pad(0, 8))
style(B, "btn-link", normal=merge(BTN_N, fill("none"), border("border", 1, ""), radius(5),
                                  font(13, 18, False, "accent", "center")),
      hover=fill("tint"), pressed=fill("tintPressed"), focus=FOCUS, normal__inner_border=pad(0, 2),
      normal__icon={"background-position": "center center"})
# A whole-row click target over list-row text: clear until hovered.
style(B, "row-link", normal=merge(BTN_N, fill("none"), border("border", 0, ""), radius(0)),
      hover=merge(fill("rowHover"), border("border", 0, "")), pressed=merge(fill("rowPressed"), border("border", 0, "")),
      focus=merge(fill("none"), border("border", 0, ""), NOGLOW))
style(B, "btn-icon", normal=merge(BTN_N, fill("none"), border("border", 1, "")),
      hover=fill("none"), pressed=fill("none"), focus=merge(fill("none"), NOGLOW),
      normal__icon={"-fm-icon-color": C["text2"], "-fm-icon-padding": "0pt"}, normal__inner_border=pad(0))

# Button bars: one style covers a segment and its active (checked) state.
for bar in ("button_bar", "button_bar_segment"):
    style(bar, "nav", **(dict(normal=fill("none"), normal__button_bar_divider=border("border", 0, "")) if bar == "button_bar" else dict(
        normal=merge(fill("none"), border("border", 1, ""), radius(5), font(13, 18, False, "navText", "center")),
        hover=fill("navHover"), pressed=fill("navHover"),
        checked=merge(fill("surface"), border("border", 0, ""), font(13, 18, True, "navActiveText", "center")),
        focus__inner_border=GLOW)))
    style(bar, "tabs", **(dict(normal=fill("none"), normal__button_bar_divider=border("border", 0, "")) if bar == "button_bar" else dict(
        normal=merge(fill("none"), border("border", 2, ""), radius(0), font(13, 18, True, "text2", "center")),
        hover=merge(fill("raised"), {"color": C["text"]}), pressed=fill("tintPressed"),
        checked=merge(fill("none"), {"color": C["accent"]}, border("accent", 2, "b")),
        focus__inner_border=GLOW)))

S_ = "shape"
style(S_, "panel-head", normal=merge(fill("surface"), border("border", 1, "b")))
style(S_, "card", normal=merge(fill("surface"), border("border"), radius(8)))
style(S_, "well", normal=merge(fill("raised"), border("border"), radius(5)))
style(S_, "line", normal=merge(fill("border"), border("border", 1, "")))
style(S_, "row-internal", normal=merge(fill("internal"), border("border", 1, "b")))
style(S_, "row-locked", normal=merge(fill("locked"), border("border", 1, "b")))

style("part", "part-nav", normal=merge(fill("navFill"), border("navLine", 1, "b")))
# Card windows are white, not the window grey (guide p. 12): the body part of every card layout.
# List rows: white with a 1-pt bottom line.
style("part", "part-row", normal=merge(fill("surface"), border("border", 1, "b")))
style("part", "part-card", normal=merge(fill("surface"), border("border", 1, "")))


# --- Emit -------------------------------------------------------------------------
# A named style on `shape` copies the rectangle slots; on `part` the body slots.
COPY_FROM = {"shape": "rounded", "part": "body"}


def emit():
    out = ["/* Still Water: generated by ui/still-water/build_theme.py. Do not edit. */", ""]

    def block(sel, props):
        out.append(sel + "\n{")
        out.extend(f"\t{k}: {v};" for k, v in props.items())
        out.append("}")

    out.append("/* Object Styles */")
    for (obj, state, comp), props in sorted(base.items()):
        block(f"{obj}:{state} .{comp}", props)
    out.append("/* Custom Styles */")
    names = {}
    for obj, name, o in STYLES:
        src = COPY_FROM.get(obj, obj)
        slots = {(s, c): copy.deepcopy(p) for (ob, s, c), p in base.items() if ob == src}
        for key, props in o.items():
            slots.setdefault(key, {}).update(props)
        for (state, comp), props in sorted(slots.items()):
            if props:
                block(f"{obj}.{name}:{state} .{comp}", props)
        names[name] = name
    return "\n".join(out) + "\n", names


if __name__ == "__main__":
    verb = sys.argv[1] if len(sys.argv) > 1 else "create"
    css, names = emit()
    OUT_CSS.write_text(css, encoding="utf-8")
    palette = {"swatch1": C["accent"], "swatch2": C["text"], "swatch3": C["border"],
               "swatch4": C["window"], "swatch5": C["focus"]}
    if verb == "create":
        op = {"op": "create:theme", "displayName": "Still Water", "base": "Apex Blue",
              "group": "Coverline", "css": css, "colorPalette": palette, "namedStyleNames": names}
    else:
        op = {"op": "update:theme", "name": "Still Water", "css": css,
              "colorPalette": palette, "namedStyleNames": names}
    (OUT_OPS / f"still-water-{verb}.ndjson").write_text(json.dumps(op) + "\n", encoding="utf-8")
    print(f"{len(css.splitlines())} lines, {len(names)} named styles -> {OUT_CSS.name}, still-water-{verb}.ndjson")
