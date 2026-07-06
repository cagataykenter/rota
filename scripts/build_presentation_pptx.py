#!/usr/bin/env python3
"""Build world-class PPTX using assertion-evidence design.

Design principles applied:
- Assertion-Evidence: slide title IS the takeaway (Garner & Alley, Penn State)
- Cognitive Load Theory: max 3-5 items per slide (Sweller)
- Tufte: maximize data-ink ratio, no chartjunk
- Dual Coding: text + visual on every evidence slide
- Signaling: color-coded sections, visual hierarchy
- Contiguity: related text near its visual
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

OUTPUT = Path("thesis/pdf/presentation.pptx")
FIG = Path("analysis/figures")

# Design tokens — refined palette
NAVY = RGBColor(0x0F, 0x17, 0x24)
NAVY_MID = RGBColor(0x1B, 0x2A, 0x3D)
TEAL = RGBColor(0x00, 0xB8, 0xA9)
TEAL_SOFT = RGBColor(0xE0, 0xF7, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
OFF = RGBColor(0xF8, 0xF9, 0xFA)
DARK = RGBColor(0x21, 0x21, 0x21)
MID = RGBColor(0x61, 0x61, 0x61)
LIGHT = RGBColor(0xBD, 0xBD, 0xBD)
LGRAY = RGBColor(0xF0, 0xF0, 0xF0)
ORANGE = RGBColor(0xFF, 0x6D, 0x00)
GREEN = RGBColor(0x43, 0xA0, 0x47)
RED = RGBColor(0xE5, 0x39, 0x35)
BLUE = RGBColor(0x1E, 0x88, 0xE5)

SW, SH = Inches(13.333), Inches(7.5)
sn = [0]


def P():
    p = Presentation()
    p.slide_width, p.slide_height = SW, SH
    return p


def S(prs):
    sn[0] += 1
    return prs.slides.add_slide(prs.slide_layouts[6])


def bg(s, c):
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = c


def R(s, l, t, w, h, c, radius=None):
    """Rectangle, optionally rounded."""
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = s.shapes.add_shape(shape_type, l, t, w, h)
    sh.line.fill.background()
    sh.fill.solid()
    sh.fill.fore_color.rgb = c
    if radius:
        sh.adjustments[0] = radius
    return sh


def T(s, l, t, w, h, text, sz=18, b=False, c=DARK, a=PP_ALIGN.LEFT, fn="Calibri"):
    tb = s.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(sz)
    p.font.bold = b
    p.font.color.rgb = c
    p.font.name = fn
    p.alignment = a


def B(s, l, t, w, h, items, sz=15, c=DARK, sp=8):
    tb = s.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(sz)
        p.font.color.rgb = c
        p.font.name = "Calibri"
        p.space_after = Pt(sp)


def FT(s):
    """Footer bar."""
    R(s, Inches(0), SH - Inches(0.35), SW, Inches(0.35), NAVY)
    T(
        s,
        Inches(0.5),
        SH - Inches(0.33),
        Inches(5),
        Inches(0.3),
        "Kenter & Akbaş — Boğaziçi University 2026",
        sz=8,
        c=LIGHT,
    )
    T(
        s,
        SW - Inches(1),
        SH - Inches(0.33),
        Inches(0.8),
        Inches(0.3),
        str(sn[0]),
        sz=8,
        c=LIGHT,
        a=PP_ALIGN.RIGHT,
    )


def HB(s, assertion):
    """Assertion-evidence header: title IS the claim."""
    R(s, Inches(0), Inches(0), SW, Inches(1.15), NAVY)
    # Teal accent line
    R(s, Inches(0), Inches(1.15), SW, Inches(0.04), TEAL)
    T(s, Inches(0.7), Inches(0.2), Inches(11.5), Inches(0.8), assertion, sz=22, b=True, c=WHITE)


def TB(s, text, y=None):
    """Takeaway box — the 'so what?' at bottom."""
    yp = y or (SH - Inches(1.3))
    R(s, Inches(0.5), yp, Inches(12.3), Inches(0.65), TEAL, radius=0.05)
    T(
        s,
        Inches(0.9),
        yp + Inches(0.08),
        Inches(11.5),
        Inches(0.5),
        f"→  {text}",
        sz=12,
        b=True,
        c=WHITE,
    )


def SB(s, x, y, num, unit, label, nc=TEAL):
    """Stat block — big number."""
    T(s, x, y, Inches(2.4), Inches(0.7), str(num), sz=40, b=True, c=nc, a=PP_ALIGN.CENTER)
    T(s, x, y + Inches(0.65), Inches(2.4), Inches(0.25), unit, sz=10, c=LIGHT, a=PP_ALIGN.CENTER)
    T(s, x, y + Inches(0.9), Inches(2.4), Inches(0.4), label, sz=10, c=MID, a=PP_ALIGN.CENTER)


def IMG(s, path, l, t, w, h):
    if Path(path).exists():
        s.shapes.add_picture(str(path), l, t, w, h)


def TBL(s, l, t, w, headers, rows):
    nr, nc = len(rows) + 1, len(headers)
    h = Inches(0.32 * nr)
    ts = s.shapes.add_table(nr, nc, l, t, w, h)
    tbl = ts.table
    for j, hd in enumerate(headers):
        c = tbl.cell(0, j)
        c.text = hd
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY
        for p in c.text_frame.paragraphs:
            p.font.size, p.font.bold = Pt(10), True
            p.font.color.rgb, p.font.name = WHITE, "Calibri"
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = tbl.cell(i + 1, j)
            c.text = str(val)
            if i % 2 == 0:
                c.fill.solid()
                c.fill.fore_color.rgb = LGRAY
            for p in c.text_frame.paragraphs:
                p.font.size = Pt(9)
                p.font.color.rgb, p.font.name = DARK, "Calibri"


def CARD(s, x, y, w, h, title, body, accent=TEAL):
    """Card component with accent top bar."""
    R(s, x, y, w, h, WHITE, radius=0.04)
    R(s, x, y, w, Inches(0.05), accent)
    T(
        s,
        x + Inches(0.15),
        y + Inches(0.15),
        w - Inches(0.3),
        Inches(0.4),
        title,
        sz=13,
        b=True,
        c=DARK,
    )
    T(s, x + Inches(0.15), y + Inches(0.55), w - Inches(0.3), h - Inches(0.7), body, sz=10, c=MID)


# =================================================================


def build():
    prs = P()
    sn[0] = 0
    F = str(FIG)

    # ── TITLE ──
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(0), Inches(3.35), SW, Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(1.2),
        Inches(11.7),
        Inches(1.8),
        "Psychometric Campus\nMobility Design",
        sz=48,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
        fn="Calibri",
    )
    T(
        s,
        Inches(0.8),
        Inches(3.7),
        Inches(11.7),
        Inches(0.6),
        "Agent-Based Route Optimization & Infrastructure Planning",
        sz=17,
        c=RGBColor(0x90, 0xA4, 0xAE),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(5.0),
        Inches(11.7),
        Inches(0.4),
        "Çağatay Kenter   ·   Bora Akbaş",
        sz=18,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(5.5),
        Inches(11.7),
        Inches(0.4),
        "Boğaziçi University  —  Management Information Systems  —  March 2026",
        sz=12,
        c=RGBColor(0x78, 0x90, 0x9C),
        a=PP_ALIGN.CENTER,
    )
    # Decorative circles
    for i in range(7):
        R(
            s,
            Inches(4.5 + i * 0.65),
            Inches(6.4),
            Inches(0.1),
            Inches(0.1),
            TEAL if i == 3 else RGBColor(0x2C, 0x3E, 0x50),
        )

    # ── SECTION 01: INTRO ──
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(5.5), Inches(2.6), Inches(2.3), Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(1.5),
        Inches(11.7),
        Inches(1.2),
        "01",
        sz=80,
        b=True,
        c=RGBColor(0x2C, 0x3E, 0x50),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(3.0),
        Inches(11.7),
        Inches(0.7),
        "Introduction",
        sz=34,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(3.8),
        Inches(11.7),
        Inches(0.5),
        "Problem Statement & Research Questions",
        sz=16,
        c=RGBColor(0x90, 0xA4, 0xAE),
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    # Problem slide — assertion title
    s = S(prs)
    bg(s, OFF)
    HB(s, "Navigation Systems Ignore Personality — We Fix That")
    # Left: problem
    R(s, Inches(0.5), Inches(1.5), Inches(5.8), Inches(4.5), WHITE, 0.03)
    T(s, Inches(0.8), Inches(1.7), Inches(5.2), Inches(0.4), "THE PROBLEM", sz=11, b=True, c=ORANGE)
    B(
        s,
        Inches(0.8),
        Inches(2.2),
        Inches(5.2),
        Inches(2),
        [
            "Every nav app → same route for everyone",
            "Personality predicts mobility behavior",
            "We complement Google Maps, not compete",
        ],
        sz=14,
        c=DARK,
    )
    R(s, Inches(0.8), Inches(3.7), Inches(5.2), Inches(0.9), TEAL_SOFT, 0.05)
    T(
        s,
        Inches(1.0),
        Inches(3.8),
        Inches(4.8),
        Inches(0.7),
        '"Given WHO you are,\nWHICH route makes you happiest?"',
        sz=16,
        b=True,
        c=RGBColor(0x00, 0x69, 0x5C),
    )
    # Right: RQs
    R(s, Inches(6.7), Inches(1.5), Inches(6.1), Inches(4.5), NAVY_MID, 0.03)
    T(
        s,
        Inches(7.0),
        Inches(1.7),
        Inches(5.5),
        Inches(0.3),
        "RESEARCH QUESTIONS",
        sz=11,
        b=True,
        c=TEAL,
    )
    T(
        s,
        Inches(7.0),
        Inches(2.3),
        Inches(5.5),
        Inches(1),
        "RQ1  Can personality traits → routing\nweights → better outcomes?",
        sz=14,
        c=WHITE,
    )
    R(s, Inches(7.0), Inches(3.5), Inches(5.2), Inches(0.02), RGBColor(0x37, 0x47, 0x4F))
    T(
        s,
        Inches(7.0),
        Inches(3.8),
        Inches(5.5),
        Inches(1),
        "RQ2  Can personality demand → WHERE\nto place infrastructure?",
        sz=14,
        c=WHITE,
    )
    T(
        s,
        Inches(7.0),
        Inches(5.2),
        Inches(5.5),
        Inches(0.4),
        "End goal: Survey → Demand → Physical Design",
        sz=11,
        c=TEAL,
    )
    FT(s)

    # Campus
    s = S(prs)
    bg(s, OFF)
    HB(s, "Boğaziçi's Steep Terrain Creates Meaningful Route Choice")
    TBL(
        s,
        Inches(0.5),
        Inches(1.4),
        Inches(5.5),
        ["Parameter", "Value"],
        [
            ["Students", "~17,000"],
            ["Campus", "167 ha (6 campuses)"],
            ["Elevation", "4–135m, 84 stairways"],
            ["Network", "740 nodes, 1,892 edges"],
            ["Daily trips", "~9,360 routable"],
        ],
    )
    IMG(s, f"{F}/campus_graph_overview.png", Inches(6.5), Inches(1.3), Inches(6.3), Inches(5))
    FT(s)

    # Value pillars
    s = S(prs)
    bg(s, OFF)
    HB(s, "Five Reasons Why Psychometric Mobility Matters")
    pillars = [
        ("WHO Moves", "Infrastructure for actual users", TEAL),
        ("Cold Start", "2-min survey, instant personalization", BLUE),
        ("Equity", "Underserved profiles benefit most", ORANGE),
        ("Experience", "Satisfaction without path change", GREEN),
        ("Primitives", "γ/δ matrices for global research", RED),
    ]
    for i, (title, desc, color) in enumerate(pillars):
        x = Inches(0.3 + i * 2.55)
        R(s, x, Inches(1.5), Inches(2.35), Inches(4.2), WHITE, 0.04)
        R(s, x, Inches(1.5), Inches(2.35), Inches(0.7), color, 0.04)
        T(
            s,
            x + Inches(0.1),
            Inches(1.6),
            Inches(2.15),
            Inches(0.55),
            title,
            sz=15,
            b=True,
            c=WHITE,
            a=PP_ALIGN.CENTER,
        )
        T(
            s,
            x + Inches(0.15),
            Inches(2.5),
            Inches(2.05),
            Inches(2),
            desc,
            sz=11,
            c=MID,
            a=PP_ALIGN.CENTER,
        )
    FT(s)

    # ── SECTION 02: LIT REVIEW ──
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(5.5), Inches(2.6), Inches(2.3), Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(1.5),
        Inches(11.7),
        Inches(1.2),
        "02",
        sz=80,
        b=True,
        c=RGBColor(0x2C, 0x3E, 0x50),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(3.0),
        Inches(11.7),
        Inches(0.7),
        "Literature & Gaps",
        sz=34,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    s = S(prs)
    bg(s, OFF)
    HB(s, "Four Gaps in the Literature That This Thesis Addresses")
    gaps = [
        ("No personality →\nweight mapping", "McFadden '74\nPrato '09", ORANGE),
        ("No proactive\npersonalization", "Ory '05\nAnable '05", RED),
        ("No psychometric\ncampus ABM", "Mesa, GATSim\n2025", BLUE),
        ("No persona →\ninfra design", "Quercia '14\nNACTO", GREEN),
    ]
    for i, (gap, refs, color) in enumerate(gaps):
        x = Inches(0.3 + i * 3.2)
        R(s, x, Inches(1.5), Inches(2.9), Inches(4.2), WHITE, 0.04)
        R(s, x + Inches(0.8), Inches(1.8), Inches(1.3), Inches(1.3), color, 0.04)
        T(
            s,
            x + Inches(0.85),
            Inches(1.85),
            Inches(1.2),
            Inches(1.2),
            f"0{i + 1}",
            sz=36,
            b=True,
            c=WHITE,
            a=PP_ALIGN.CENTER,
        )
        T(
            s,
            x + Inches(0.15),
            Inches(3.3),
            Inches(2.6),
            Inches(1.2),
            gap,
            sz=13,
            b=True,
            c=DARK,
            a=PP_ALIGN.CENTER,
        )
        T(
            s,
            x + Inches(0.15),
            Inches(4.7),
            Inches(2.6),
            Inches(0.6),
            refs,
            sz=9,
            c=LIGHT,
            a=PP_ALIGN.CENTER,
        )
    FT(s)

    # ── SECTION 03: ARCHITECTURE ──
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(5.5), Inches(2.6), Inches(2.3), Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(1.5),
        Inches(11.7),
        Inches(1.2),
        "03",
        sz=80,
        b=True,
        c=RGBColor(0x2C, 0x3E, 0x50),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(3.0),
        Inches(11.7),
        Inches(0.7),
        "System Architecture",
        sz=34,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    # MNL
    s = S(prs)
    bg(s, OFF)
    HB(s, "An MNL Cost Function Maps Personality to Route Preferences")
    R(s, Inches(0.5), Inches(1.5), Inches(12.3), Inches(1.5), TEAL_SOFT, 0.04)
    T(
        s,
        Inches(1),
        Inches(1.6),
        Inches(11.3),
        Inches(0.5),
        "C(r, p) = Σₖ βₖ(p) · fₖ(r)     where     βₖ(p) = β₀ₖ + Σⱼ γₖⱼ · Ψⱼ",
        sz=24,
        b=True,
        c=NAVY,
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(1),
        Inches(2.3),
        Inches(11.3),
        Inches(0.4),
        "Alignment = 1 − C(r,p)  ·  Higher = better persona-route match",
        sz=13,
        c=MID,
        a=PP_ALIGN.CENTER,
    )
    CARD(
        s,
        Inches(0.5),
        Inches(3.3),
        Inches(3.8),
        Inches(2.5),
        "8 Route Attributes (fₖ)",
        "time · scenic · elevation\nreliability · carbon · crowding\nweather · lighting",
        TEAL,
    )
    CARD(
        s,
        Inches(4.7),
        Inches(3.3),
        Inches(3.8),
        Inches(2.5),
        "6 Personality Traits (Ψⱼ)",
        "Openness · Conscientiousness\nExtraversion · Agreeableness\nNeuroticism · Sensation Seeking",
        BLUE,
    )
    CARD(
        s,
        Inches(8.9),
        Inches(3.3),
        Inches(3.9),
        Inches(2.5),
        "γ Matrix (8×6) — PRIMARY OUTPUT",
        "How each personality dimension\nmodulates sensitivity to each\nroute attribute",
        ORANGE,
    )
    FT(s)

    # Gamma
    s = S(prs)
    bg(s, OFF)
    HB(s, "The γ Matrix Encodes Testable Personality-Route Hypotheses")
    TBL(
        s,
        Inches(0.4),
        Inches(1.4),
        Inches(8.5),
        ["Attribute", "O", "C", "E", "A", "N", "SS"],
        [
            ["time", "—", "0.10", "—", "—", "0.35", "—"],
            ["scenic", "0.30", "—", "—", "—", "—", "—"],
            ["elevation", "—", "—", "—", "—", "0.20", "-0.15"],
            ["reliability", "—", "0.35", "—", "—", "—", "—"],
            ["carbon", "—", "—", "—", "0.25", "—", "—"],
            ["crowding", "—", "—", "-0.15", "—", "0.25", "—"],
        ],
    )
    R(s, Inches(9.3), Inches(1.4), Inches(3.7), Inches(4), NAVY_MID, 0.04)
    T(
        s,
        Inches(9.5),
        Inches(1.6),
        Inches(3.3),
        Inches(0.3),
        "Reading the Matrix",
        sz=12,
        b=True,
        c=TEAL,
    )
    B(
        s,
        Inches(9.5),
        Inches(2.1),
        Inches(3.3),
        Inches(3),
        [
            "γ(time, N) = 0.35",
            "→ Anxious people rush",
            "",
            "γ(scenic, O) = 0.30",
            "→ Open people explore",
            "",
            "γ(elevation, SS) = -0.15",
            "→ Thrill-seekers climb",
        ],
        sz=11,
        c=WHITE,
        sp=4,
    )
    FT(s)

    # Archetypes
    s = S(prs)
    bg(s, OFF)
    HB(s, "Five Archetypes Capture Distinct Routing Behaviors")
    archs = [
        ("Efficient\nCommuter", "High C", "Fastest\npath", NAVY),
        ("Explorer", "High O, SS", "Scenic\nadventure", TEAL),
        ("Anxious\nWalker", "High N", "Well-lit\nflat, quiet", RED),
        ("Social\nNavigator", "High E, A", "Popular\nroutes", ORANGE),
        ("Eco-\nConscious", "High A", "Low\ncarbon", GREEN),
    ]
    for i, (name, traits, pref, color) in enumerate(archs):
        x = Inches(0.3 + i * 2.55)
        R(s, x, Inches(1.5), Inches(2.35), Inches(4.5), WHITE, 0.04)
        R(s, x, Inches(1.5), Inches(2.35), Inches(1.0), color, 0.04)
        T(
            s,
            x + Inches(0.1),
            Inches(1.55),
            Inches(2.15),
            Inches(0.9),
            name,
            sz=14,
            b=True,
            c=WHITE,
            a=PP_ALIGN.CENTER,
        )
        T(
            s,
            x + Inches(0.1),
            Inches(2.8),
            Inches(2.15),
            Inches(0.4),
            traits,
            sz=12,
            b=True,
            c=color,
            a=PP_ALIGN.CENTER,
        )
        T(
            s,
            x + Inches(0.1),
            Inches(3.5),
            Inches(2.15),
            Inches(1),
            pref,
            sz=11,
            c=MID,
            a=PP_ALIGN.CENTER,
        )
    FT(s)

    # Simulation
    s = S(prs)
    bg(s, OFF)
    HB(s, "2,000 Agents Simulate a Full Campus Day in Mesa 3.5")
    stats = [
        ("2,000", "agents", "per run"),
        ("6,000", "trips/day", "3 per agent"),
        ("30", "runs", "per experiment"),
        ("11", "zones", "campus demand"),
    ]
    for i, (n, u, l) in enumerate(stats):
        SB(s, Inches(0.3 + i * 3.2), Inches(1.5), n, u, l)
    B(
        s,
        Inches(0.8),
        Inches(3.8),
        Inches(11.5),
        Inches(2),
        [
            "PersonaProfile → MNL weight derivation → A* shortest path on 740-node graph",
            "Three daily trips: Morning (08:00) → Lunch (12:00) → Evening (17:00)",
            "Persona-weighted edge cost: w(u,v) = Σₖ βₖ(p) · fₖ(u,v)",
        ],
        sz=13,
    )
    FT(s)

    # ── SECTION 04: PSYCHOMETRIC ──
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(5.5), Inches(2.6), Inches(2.3), Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(1.5),
        Inches(11.7),
        Inches(1.2),
        "04",
        sz=80,
        b=True,
        c=RGBColor(0x2C, 0x3E, 0x50),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(3.0),
        Inches(11.7),
        Inches(0.7),
        "Psychometric Framework",
        sz=34,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    s = S(prs)
    bg(s, OFF)
    HB(s, "A 2-Minute Survey Enables Instant Personalization")
    CARD(
        s,
        Inches(0.5),
        Inches(1.5),
        Inches(4),
        Inches(2),
        "TIPI-TR (Atak, 2013)",
        "10 items · 2 minutes\nα = .81–.86\nHighest reliability worldwide",
        TEAL,
    )
    CARD(
        s,
        Inches(4.8),
        Inches(1.5),
        Inches(4),
        Inches(2),
        "BFI-2-XS Backup",
        "15 items · 3 minutes\nCemalcilar et al., 2021\nNationally validated",
        BLUE,
    )
    CARD(
        s,
        Inches(9.1),
        Inches(1.5),
        Inches(3.9),
        Inches(2),
        "LLM Re-Ranking",
        "GPT-4o-mini · temp=0.0\n90%+ cache hit rate\nAdds context awareness",
        NAVY,
    )
    R(s, Inches(0.5), Inches(4.0), Inches(12.3), Inches(1.5), NAVY_MID, 0.03)
    T(
        s,
        Inches(0.8),
        Inches(4.1),
        Inches(11.7),
        Inches(0.3),
        "END-TO-END PIPELINE",
        sz=11,
        b=True,
        c=TEAL,
    )
    T(
        s,
        Inches(0.8),
        Inches(4.5),
        Inches(11.7),
        Inches(0.8),
        "Survey (2 min)  →  TIPI-TR Scoring  →  Classification (< 1ms)  →  MNL Weights  →  A* Pathfinding  →  Route",
        sz=15,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    # ── SECTION 05: EXPERIMENTS ──
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(5.5), Inches(2.6), Inches(2.3), Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(1.5),
        Inches(11.7),
        Inches(1.2),
        "05",
        sz=80,
        b=True,
        c=RGBColor(0x2C, 0x3E, 0x50),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(3.0),
        Inches(11.7),
        Inches(0.7),
        "Simulation Experiments",
        sz=34,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    # Exp 1
    s = S(prs)
    bg(s, OFF)
    HB(s, "Persona-Weighted Routing Outperforms Baseline in Every Run")
    SB(s, Inches(0.3), Inches(1.5), "9/9", "tests", "all p < .001")
    SB(s, Inches(3.0), Inches(1.5), "10.3", "Cohen's d", "run-level effect")
    SB(s, Inches(5.7), Inches(1.5), "1.563", "Cohen's d", "Reserved archetype")
    SB(s, Inches(8.4), Inches(1.5), "+0.43%", "", "alignment gain")
    TB(
        s,
        "Consistent direction, modest per-agent effect. Extreme personalities (Anxious Walker) benefit most.",
    )
    FT(s)

    # Exp 2+3
    s = S(prs)
    bg(s, OFF)
    HB(s, "Personality Data Enables Fleet Optimization and Congestion Control")
    R(s, Inches(0.5), Inches(1.5), Inches(5.8), Inches(4), WHITE, 0.03)
    T(
        s,
        Inches(0.8),
        Inches(1.7),
        Inches(5.2),
        Inches(0.3),
        "EXP 2: FLEET REBALANCING",
        sz=11,
        b=True,
        c=BLUE,
    )
    SB(s, Inches(1.5), Inches(2.2), "-21.4%", "wait time", "d = -0.747")
    R(s, Inches(6.7), Inches(1.5), Inches(6.1), Inches(4), WHITE, 0.03)
    T(
        s,
        Inches(7.0),
        Inches(1.7),
        Inches(5.5),
        Inches(0.3),
        "EXP 3: LOAD BALANCING",
        sz=11,
        b=True,
        c=GREEN,
    )
    SB(s, Inches(8.5), Inches(2.2), "-17%", "congestion", "d = -3.587")
    TB(s, "Persona-predictive positioning and behavioral routing produce medium-to-large effects")
    FT(s)

    # Exp 4
    s = S(prs)
    bg(s, OFF)
    HB(s, "Multi-Modal Transport Cuts Travel Time 43% — Scooter Dominates")
    TBL(
        s,
        Inches(0.4),
        Inches(1.4),
        Inches(6.2),
        ["Metric", "Walk-Only", "Multi-Modal", "Δ"],
        [
            ["Travel time", "2,158s", "1,236s", "-43%"],
            ["CO₂/trip", "0g", "64.7g", "+65g"],
            ["Walk share", "100%", "62%", ""],
            ["Scooter share", "0%", "35%", "Dominant"],
            ["Bicycle", "—", "0%", "Terrain"],
        ],
    )
    IMG(s, f"{F}/fig_mesa_mode_split.png", Inches(7), Inches(1.3), Inches(6), Inches(4.5))
    TB(
        s,
        "Zero bicycle adoption validates terrain sensitivity. Electric scooters handle steep grades.",
    )
    FT(s)

    # ── SECTION 06: FIELD STUDY ──
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(5.5), Inches(2.6), Inches(2.3), Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(1.5),
        Inches(11.7),
        Inches(1.2),
        "06",
        sz=80,
        b=True,
        c=RGBColor(0x2C, 0x3E, 0x50),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(3.0),
        Inches(11.7),
        Inches(0.7),
        "Field Study — Real Data",
        sz=34,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    # Phase 1
    s = S(prs)
    bg(s, OFF)
    HB(s, "26 Real Responses Reveal Campus Personality Profile")
    SB(s, Inches(0.3), Inches(1.5), "26", "responses", "in 16 hours")
    SB(s, Inches(3.0), Inches(1.5), "19", "eligible", "73% pass rate")
    SB(s, Inches(5.7), Inches(1.5), "< 3", "minutes", "survey time")
    SB(s, Inches(8.4), Inches(1.5), "100%", "undergrad", "BÜ students")
    TB(s, "Phase 1 screening complete. Instrument: TIPI-TR + sensation seeking + mode preferences.")
    FT(s)

    # Real vs synthetic
    s = S(prs)
    bg(s, OFF)
    HB(s, "Real Students Are Dramatically Different from National Norms")
    TBL(
        s,
        Inches(0.4),
        Inches(1.4),
        Inches(5.5),
        ["Trait", "Real", "Synthetic", "d"],
        [
            ["Extraversion", "0.779", "0.486", "+1.86"],
            ["Sensation Seek.", "0.728", "0.477", "+1.19"],
            ["Agreeableness", "0.699", "0.559", "+1.10"],
            ["Openness", "0.753", "0.616", "+0.83"],
            ["Neuroticism", "0.359", "0.428", "-0.42"],
        ],
    )
    IMG(
        s,
        f"{F}/fig_real_vs_synthetic_means.png",
        Inches(6.3),
        Inches(1.3),
        Inches(6.5),
        Inches(4.5),
    )
    TB(
        s,
        "National norms ≠ campus reality. Campus-specific data is essential for valid simulation.",
    )
    FT(s)

    # Delta validation
    s = S(prs)
    bg(s, OFF)
    HB(s, "70% of Delta Matrix Hypotheses Confirmed with Real Data (p = .047)")
    B(
        s,
        Inches(0.6),
        Inches(1.4),
        Inches(5.5),
        Inches(3),
        [
            "16/23 hypothesized signs match empirical data",
            "Binomial test: p = 0.047 (significant at α = .05)",
            "",
            "Scooter ↔ Conscientiousness: ρ = -0.41  ★",
            "Bicycle ↔ Openness: ρ = +0.37",
            "Shuttle ↔ Openness: ρ = -0.38",
        ],
        sz=13,
    )
    IMG(
        s,
        f"{F}/fig_trait_mode_correlation_heatmap.png",
        Inches(6.5),
        Inches(1.3),
        Inches(6.3),
        Inches(4.5),
    )
    TB(s, "First empirical validation of the δ matrix with real Boğaziçi personality-mode data")
    FT(s)

    # Calibration + field
    s = S(prs)
    bg(s, OFF)
    HB(s, "Campus Calibration Improves Alignment; Persona Routing Boosts Satisfaction")
    R(s, Inches(0.4), Inches(1.4), Inches(6), Inches(2.2), WHITE, 0.03)
    T(
        s,
        Inches(0.6),
        Inches(1.5),
        Inches(5.6),
        Inches(0.3),
        "CALIBRATED SIMULATION",
        sz=10,
        b=True,
        c=TEAL,
    )
    TBL(
        s,
        Inches(0.5),
        Inches(1.9),
        Inches(5.8),
        ["Condition", "National", "Boğaziçi", "d"],
        [
            ["Walk-only", "0.714", "0.733", "+41.5***"],
            ["Multi-modal", "0.458", "0.465", "+12.7***"],
        ],
    )
    R(s, Inches(6.8), Inches(1.4), Inches(6.1), Inches(2.2), WHITE, 0.03)
    T(
        s,
        Inches(7.0),
        Inches(1.5),
        Inches(5.7),
        Inches(0.3),
        "SYNTHETIC FIELD RESULTS",
        sz=10,
        b=True,
        c=ORANGE,
    )
    TBL(
        s,
        Inches(6.9),
        Inches(1.9),
        Inches(5.9),
        ["Metric", "Control", "Persona", "d"],
        [["Satisfaction", "4.59", "5.14", "1.169***"], ["Commercial", "4.17", "4.80", "1.445***"]],
    )
    TB(
        s,
        "Persona routing changes HOW THEY FEEL, not WHERE they walk. "
        "Campus calibration improves simulation validity.",
    )
    FT(s)

    # ── APP SCREENSHOTS ──
    s = S(prs)
    bg(s, OFF)
    HB(s, "Pilot App: 6-Step User Flow (Streamlit)")
    # 2x3 grid of key screenshots
    APP = "data/app_images"
    shots = [
        (f"{APP}/app_01_login.png", "1. Giriş"),
        (f"{APP}/app_02_welcome_kvkk.png", "2. KVKK Onayı"),
        (f"{APP}/app_03_survey_tipi.png", "3. Kişilik Anketi"),
        (f"{APP}/app_05_persona_result.png", "4. Profil Sonucu"),
        (f"{APP}/app_06_route_select.png", "5. Rota Seçimi"),
        (f"{APP}/app_10_gps_tracking.png", "6. GPS Takibi"),
    ]
    for i, (path, label) in enumerate(shots):
        col = i % 3
        row = i // 3
        x = Inches(0.3 + col * 4.3)
        y = Inches(1.3 + row * 3.0)
        IMG(s, path, x, y, Inches(4.0), Inches(2.5))
        T(
            s,
            x,
            y + Inches(2.5),
            Inches(4.0),
            Inches(0.3),
            label,
            sz=9,
            b=True,
            c=MID,
            a=PP_ALIGN.CENTER,
        )
    FT(s)

    # Route map + multimodal cards
    s = S(prs)
    bg(s, OFF)
    HB(s, "Route Recommendation: Map + Multi-Modal Options")
    IMG(s, f"{APP}/app_07_route_map.png", Inches(0.3), Inches(1.3), Inches(6.3), Inches(4.5))
    IMG(s, f"{APP}/app_09_route_cards.png", Inches(6.8), Inches(1.3), Inches(6.2), Inches(4.5))
    TB(
        s,
        "Walk-only route on interactive campus map (left) + Multi-modal route cards with CO₂, time, segments (right)",
    )
    FT(s)

    # ── SECTION 07: INFRA DESIGN ──
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(5.5), Inches(2.6), Inches(2.3), Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(1.5),
        Inches(11.7),
        Inches(1.2),
        "07",
        sz=80,
        b=True,
        c=RGBColor(0x2C, 0x3E, 0x50),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(3.0),
        Inches(11.7),
        Inches(0.7),
        "Infrastructure Design",
        sz=34,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    # Pipeline
    s = S(prs)
    bg(s, OFF)
    HB(s, "From 2-Minute Survey to Physical Infrastructure Placement")
    steps = [
        ("Survey", "2 min", TEAL),
        ("Persona\nProfile", "OCEAN+SS", BLUE),
        ("Demand\nMap", "per zone", ORANGE),
        ("P-Median\nOptimize", "placement", RED),
        ("Design\nOutput", "coordinates", NAVY),
    ]
    for i, (label, sub, color) in enumerate(steps):
        x = Inches(0.5 + i * 2.55)
        R(s, x, Inches(1.8), Inches(2.1), Inches(2.1), color, 0.06)
        T(
            s,
            x + Inches(0.1),
            Inches(2.0),
            Inches(1.9),
            Inches(1),
            label,
            sz=16,
            b=True,
            c=WHITE,
            a=PP_ALIGN.CENTER,
        )
        T(
            s,
            x + Inches(0.1),
            Inches(3.0),
            Inches(1.9),
            Inches(0.4),
            sub,
            sz=10,
            c=RGBColor(0xE0, 0xE0, 0xE0),
            a=PP_ALIGN.CENTER,
        )
        if i < 4:
            T(
                s,
                x + Inches(2.1),
                Inches(2.5),
                Inches(0.45),
                Inches(0.5),
                "→",
                sz=22,
                b=True,
                c=LIGHT,
                a=PP_ALIGN.CENTER,
            )
    TB(s, "WHO uses WHAT → WHERE to build → HOW to build → WHY to build")
    FT(s)

    # Suitability
    s = S(prs)
    bg(s, OFF)
    HB(s, "Scooters Access 76% of Campus vs 53% for Bicycles (23-Point Gap)")
    TBL(
        s,
        Inches(0.4),
        Inches(1.4),
        Inches(5.5),
        ["Mode", "Suitable", "Max Grade"],
        [
            ["Bicycle", "53%", "5% (AASHTO)"],
            ["E-Scooter", "76%", "10% (NACTO)"],
            ["Shuttle", "49%", "8% roads"],
        ],
    )
    IMG(
        s,
        f"{F}/fig_infra_suitability_summary.png",
        Inches(6.3),
        Inches(1.3),
        Inches(6.5),
        Inches(4.5),
    )
    TB(
        s,
        "Electric propulsion adds 23 percentage points of campus coverage — explaining the 35% scooter mode share",
    )
    FT(s)

    # Placement
    s = S(prs)
    bg(s, OFF)
    HB(s, "Persona-Optimized Dock Placement Outperforms Uniform by 14%")
    TBL(
        s,
        Inches(0.4),
        Inches(1.4),
        Inches(5),
        ["Mode", "Current", "Persona", "Gain"],
        [
            ["Scooter", "0.716", "0.815", "+14%"],
            ["Bike", "0.720", "0.815", "+13%"],
            ["Parking", "0.402", "0.572", "+42%"],
        ],
    )
    IMG(s, f"{F}/fig_infra_placement_scooter.png", Inches(5.8), Inches(1.3), Inches(7), Inches(4.5))
    TB(s, "Persona demand produces different optimal locations than population-average demand")
    FT(s)

    # KPIs
    s = S(prs)
    bg(s, OFF)
    HB(s, "Eight CE Planning KPIs Justify the Infrastructure Investment")
    kpis = [
        ("2,397", "hrs/day", "Person-hours\nsaved", TEAL),
        ("+33.7", "kg CO₂", "Net carbon\nimpact", ORANGE),
        ("23", "docks", "Year-1 scooter\ninfrastructure", BLUE),
        ("0.007", "Gini", "Service\nequity", GREEN),
    ]
    for i, (num, unit, label, color) in enumerate(kpis):
        x = Inches(0.3 + i * 3.2)
        R(s, x, Inches(1.5), Inches(2.9), Inches(2.5), WHITE, 0.04)
        SB(s, x + Inches(0.25), Inches(1.6), num, unit, label, color)
    kpis2 = [
        ("+328", "trips/day", "Induced\ndemand"),
        ("0.815", "score", "Infra\ncoverage"),
        ("8%", "year-1", "Scooter\nshare"),
        ("A", "HCM", "Pedestrian\nLOS"),
    ]
    for i, (num, unit, label) in enumerate(kpis2):
        x = Inches(0.3 + i * 3.2)
        R(s, x, Inches(4.3), Inches(2.9), Inches(1.6), WHITE, 0.04)
        T(
            s,
            x + Inches(0.2),
            Inches(4.4),
            Inches(2.5),
            Inches(0.5),
            num,
            sz=22,
            b=True,
            c=TEAL,
            a=PP_ALIGN.CENTER,
        )
        T(
            s,
            x + Inches(0.2),
            Inches(4.9),
            Inches(2.5),
            Inches(0.2),
            unit,
            sz=9,
            c=LIGHT,
            a=PP_ALIGN.CENTER,
        )
        T(
            s,
            x + Inches(0.2),
            Inches(5.15),
            Inches(2.5),
            Inches(0.4),
            label,
            sz=9,
            c=MID,
            a=PP_ALIGN.CENTER,
        )
    FT(s)

    # ── SECTION 08: SUMMARY ──
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(5.5), Inches(2.6), Inches(2.3), Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(1.5),
        Inches(11.7),
        Inches(1.2),
        "08",
        sz=80,
        b=True,
        c=RGBColor(0x2C, 0x3E, 0x50),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(3.0),
        Inches(11.7),
        Inches(0.7),
        "Summary & Next Steps",
        sz=34,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    # Results
    s = S(prs)
    bg(s, OFF)
    HB(s, "Every Experiment Produced Significant Results")
    TBL(
        s,
        Inches(0.4),
        Inches(1.4),
        Inches(12.5),
        ["Experiment", "Key Metric", "Effect", "Sig"],
        [
            ["1. Persona routing", "Alignment", "+0.43% (d=0.149)", "9/9 ***"],
            ["2. Fleet rebalancing", "Wait time", "-21.4% (d=-0.747)", "**"],
            ["3. Load balancing", "Congestion", "-17% (d=-3.587)", "***"],
            ["4. Multi-modal", "Travel time", "-43%", "***"],
            ["5. Satisfaction", "User rating", "d = 1.169", "***"],
            ["6. Commercial", "Willingness", "d = 1.445", "***"],
            ["7. Delta validation", "Sign match", "70% (16/23)", "* p=.047"],
            ["8. Calibration", "Alignment", "+0.019 (d=+41.5)", "***"],
        ],
    )
    FT(s)

    # Contributions
    s = S(prs)
    bg(s, OFF)
    HB(s, "Seven Contributions to Transport Psychology and Campus Design")
    contribs = [
        ("MNL cost function with γ matrix (8×6)", TEAL),
        ("Agent-based simulation — 2,000 agents, 4 experiments", BLUE),
        ("Multi-modal extension — δ matrix (5×6) for mode choice", ORANGE),
        ("Real data validation — 70% delta confirmation (p=.047)", GREEN),
        ("Campus-calibrated simulation — Boğaziçi distributions", NAVY),
        ("Infrastructure design — p-median with coordinates", RED),
        ("CE KPI synthesis — 8 standard planning metrics", RGBColor(0x6A, 0x1B, 0x9A)),
    ]
    for i, (text, color) in enumerate(contribs):
        y = Inches(1.4 + i * 0.7)
        R(s, Inches(0.5), y, Inches(0.45), Inches(0.45), color, 0.06)
        T(
            s,
            Inches(0.6),
            y + Inches(0.02),
            Inches(0.35),
            Inches(0.4),
            str(i + 1),
            sz=14,
            b=True,
            c=WHITE,
            a=PP_ALIGN.CENTER,
        )
        T(s, Inches(1.2), y + Inches(0.05), Inches(11.5), Inches(0.4), text, sz=13, c=DARK)
    FT(s)

    # Next steps
    s = S(prs)
    bg(s, OFF)
    HB(s, "Three Milestones to Thesis Completion")
    timeline = [
        ("APR", "2026", "Phase 2 pilot deployment\n2-week field study with GPS tracking", TEAL),
        (
            "MAY",
            "2026",
            "Real field data analysis\nReplace synthetic baseline with real results",
            BLUE,
        ),
        ("JUN", "2026", "Final thesis revision\nDefense", ORANGE),
    ]
    for i, (month, year, task, color) in enumerate(timeline):
        y = Inches(1.5 + i * 1.6)
        R(s, Inches(0.6), y, Inches(2), Inches(1.2), color, 0.04)
        T(
            s,
            Inches(0.7),
            y + Inches(0.1),
            Inches(1.8),
            Inches(0.5),
            month,
            sz=24,
            b=True,
            c=WHITE,
            a=PP_ALIGN.CENTER,
        )
        T(
            s,
            Inches(0.7),
            y + Inches(0.6),
            Inches(1.8),
            Inches(0.4),
            year,
            sz=12,
            c=WHITE,
            a=PP_ALIGN.CENTER,
        )
        T(s, Inches(3.0), y + Inches(0.15), Inches(9.5), Inches(1), task, sz=14, c=DARK)
    T(
        s,
        Inches(0.6),
        Inches(6.2),
        Inches(12),
        Inches(0.4),
        "112 files  ·  ~20K LOC  ·  422 tests  ·  Python + Mesa 3.5 + NetworkX + Supabase",
        sz=11,
        c=LIGHT,
        a=PP_ALIGN.CENTER,
    )
    FT(s)

    # Thank you
    s = S(prs)
    bg(s, NAVY)
    R(s, Inches(5.5), Inches(3.6), Inches(2.3), Inches(0.05), TEAL)
    T(
        s,
        Inches(0.8),
        Inches(2.0),
        Inches(11.7),
        Inches(1),
        "Thank You",
        sz=52,
        b=True,
        c=WHITE,
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(4.0),
        Inches(11.7),
        Inches(0.5),
        "Çağatay Kenter  ·  Bora Akbaş",
        sz=18,
        c=RGBColor(0xB0, 0xBE, 0xC5),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(4.6),
        Inches(11.7),
        Inches(0.5),
        "Boğaziçi University — Management Information Systems",
        sz=13,
        c=RGBColor(0x78, 0x90, 0x9C),
        a=PP_ALIGN.CENTER,
    )
    T(
        s,
        Inches(0.8),
        Inches(5.5),
        Inches(11.7),
        Inches(0.4),
        "Questions?",
        sz=20,
        c=TEAL,
        a=PP_ALIGN.CENTER,
    )

    prs.save(str(OUTPUT))
    n = len(prs.slides)
    mb = OUTPUT.stat().st_size / (1024 * 1024)
    print(f"Done: {OUTPUT} ({mb:.1f} MB, {n} slides)")


if __name__ == "__main__":
    build()
