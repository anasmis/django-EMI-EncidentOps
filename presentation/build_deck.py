# -*- coding: utf-8 -*-
"""Generate the IncidentOps Campus defense slide deck (16:9).

A real presentation: concise speaker-facing slides, big visuals, screenshots
and lightweight diagrams drawn with shapes — not a copy of the report.
"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.ns import qn

BASE = Path(__file__).resolve().parent.parent
IMG = BASE / "rapport" / "img"

# ---- palette (matches the report) -------------------------------------------
INK      = RGBColor(0x0F, 0x17, 0x2A)
INDIGO   = RGBColor(0x4F, 0x46, 0xE5)
INDIGO_L = RGBColor(0xEE, 0xF2, 0xFF)
SLATE    = RGBColor(0x47, 0x55, 0x69)
SLATE_L  = RGBColor(0xF1, 0xF5, 0xF9)
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
EMERALD  = RGBColor(0x05, 0x96, 0x69)
AMBER    = RGBColor(0xD9, 0x77, 0x06)
ROSE     = RGBColor(0xE1, 0x1D, 0x48)
SKY      = RGBColor(0x02, 0x84, 0xC7)
CLOUD    = RGBColor(0xCB, 0xD5, 0xE1)

FONT = "Calibri"
FONT_H = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


# ---- helpers ----------------------------------------------------------------
def slide():
    return prs.slides.add_slide(BLANK)


def bg(s, color):
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = color


def _set_font(run, size, color, bold, italic, font):
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font


def textbox(s, x, y, w, h, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """lines: list of dicts {text,size,color,bold,italic,space_after,bullet,level,font}"""
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.auto_size = MSO_AUTO_SIZE.NONE
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ln.get("align", align)
        p.level = ln.get("level", 0)
        if ln.get("space_after") is not None:
            p.space_after = Pt(ln["space_after"])
        if ln.get("space_before") is not None:
            p.space_before = Pt(ln["space_before"])
        if ln.get("line_spacing"):
            p.line_spacing = ln["line_spacing"]
        segs = ln["text"] if isinstance(ln["text"], list) else [(ln["text"], {})]
        for j, (txt, ov) in enumerate(segs):
            r = p.add_run()
            r.text = txt
            _set_font(
                r,
                ov.get("size", ln.get("size", 18)),
                ov.get("color", ln.get("color", INK)),
                ov.get("bold", ln.get("bold", False)),
                ov.get("italic", ln.get("italic", False)),
                ov.get("font", ln.get("font", FONT)),
            )
        if ln.get("bullet"):
            _bullet(p, ln.get("bullet_color", INDIGO))
        else:
            _no_bullet(p)
    return tb


def _no_bullet(p):
    pPr = p._p.get_or_add_pPr()
    for tag in ("a:buChar", "a:buAutoNum", "a:buNone"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    pPr.append(p._p.makeelement(qn("a:buNone"), {}))


def _bullet(p, color):
    pPr = p._p.get_or_add_pPr()
    pPr.set("indent", "-228600")
    pPr.set("marL", "228600")
    buFont = pPr.makeelement(qn("a:buFont"), {"typeface": "Arial"})
    buChar = pPr.makeelement(qn("a:buChar"), {"char": "–"})
    pPr.append(buFont)
    pPr.append(buChar)


def rect(s, x, y, w, h, fill, line=None, line_w=None, shadow=False,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08):
    sp = s.shapes.add_shape(shape, x, y, w, h)
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w or 1)
    sp.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sp.adjustments[0] = radius
        except Exception:
            pass
    if shadow:
        _soft_shadow(sp)
    return sp


def _soft_shadow(sp):
    spPr = sp._element.spPr
    el = spPr.makeelement(qn("a:effectLst"), {})
    sh = spPr.makeelement(qn("a:outerShdw"),
                          {"blurRad": "90000", "dist": "40000",
                           "dir": "5400000", "rotWithShape": "0"})
    clr = spPr.makeelement(qn("a:srgbClr"), {"val": "0F172A"})
    alpha = spPr.makeelement(qn("a:alpha"), {"val": "18000"})
    clr.append(alpha)
    sh.append(clr)
    el.append(sh)
    spPr.append(el)


def shape_text(sp, lines, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE):
    tf = sp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ln.get("align", align)
        if ln.get("space_after") is not None:
            p.space_after = Pt(ln["space_after"])
        segs = ln["text"] if isinstance(ln["text"], list) else [(ln["text"], {})]
        for txt, ov in segs:
            r = p.add_run()
            r.text = txt
            _set_font(r, ov.get("size", ln.get("size", 14)),
                      ov.get("color", ln.get("color", INK)),
                      ov.get("bold", ln.get("bold", False)),
                      ov.get("italic", ln.get("italic", False)),
                      ov.get("font", ln.get("font", FONT)))
        _no_bullet(p)


def arrow(s, x1, y1, x2, y2, color=SLATE, w=1.6):
    cxn = s.shapes.add_connector(2, x1, y1, x2, y2)  # straight
    cxn.line.color.rgb = color
    cxn.line.width = Pt(w)
    le = cxn.line._get_or_add_ln()
    tail = le.makeelement(qn("a:tailEnd"),
                          {"type": "triangle", "w": "med", "len": "med"})
    le.append(tail)
    return cxn


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def kicker(s, text, color=INDIGO, x=Inches(0.7), y=Inches(0.55)):
    textbox(s, x, y, Inches(8), Inches(0.4),
            [{"text": text.upper(), "size": 13, "color": color, "bold": True}])


def title(s, text, y=Inches(0.95), color=INK, size=33, x=Inches(0.7),
          w=Inches(12)):
    textbox(s, x, y, w, Inches(1.0),
            [{"text": text, "size": size, "color": color, "bold": True,
              "font": FONT_H}])


def accent_bar(s, x=Inches(0.7), y=Inches(1.75), w=Inches(1.1)):
    rect(s, x, y, w, Pt(4), INDIGO, shape=MSO_SHAPE.RECTANGLE)


def page_num(s, n):
    textbox(s, Inches(12.5), Inches(7.05), Inches(0.7), Inches(0.35),
            [{"text": str(n), "size": 11, "color": CLOUD,
              "align": PP_ALIGN.RIGHT}])
    textbox(s, Inches(0.7), Inches(7.05), Inches(5), Inches(0.35),
            [{"text": "IncidentOps Campus", "size": 11, "color": CLOUD}])


N = [0]
def footer(s):
    N[0] += 1
    page_num(s, N[0])


# =============================================================================
# SLIDE 1 — TITLE
# =============================================================================
s = slide(); bg(s, INK)
# faint accent blocks
for i, op in enumerate(range(10, 95, 12)):
    r = rect(s, Inches(0.0 + i * 1.45), Inches(7.16), Inches(0.7), Inches(0.18),
             INDIGO, shape=MSO_SHAPE.RECTANGLE)
    r.fill.fore_color.rgb = INDIGO
    _set_alpha(r, op) if False else None

# logo chip
chip = rect(s, Inches(0.75), Inches(0.7), Inches(0.95), Inches(0.95), INDIGO,
            radius=0.22)
shape_text(chip, [{"text": "Io", "size": 30, "color": WHITE, "bold": True}])
textbox(s, Inches(1.85), Inches(0.78), Inches(8), Inches(0.9),
        [{"text": "IncidentOps Campus", "size": 22, "color": WHITE, "bold": True},
         {"text": "Plateforme Django de gestion des incidents",
          "size": 13, "color": CLOUD}])

textbox(s, Inches(0.75), Inches(2.5), Inches(11.5), Inches(2.2),
        [{"text": "Gérez les incidents informatiques", "size": 46,
          "color": WHITE, "bold": True, "font": FONT_H, "line_spacing": 1.0},
         {"text": [("de votre campus, ", {"size": 46, "color": WHITE, "bold": True}),
                   ("intelligemment.", {"size": 46, "color": RGBColor(0xA5,0xB4,0xFC), "bold": True})],
          "line_spacing": 1.0}])

textbox(s, Inches(0.75), Inches(4.6), Inches(11), Inches(0.6),
        [{"text": "Développement · Sécurisation · Déploiement · CI/CD · Intelligence artificielle",
          "size": 16, "color": RGBColor(0xC7,0xD2,0xFE)}])

# author card
card = rect(s, Inches(0.75), Inches(5.5), Inches(7.2), Inches(1.3),
            RGBColor(0x1E, 0x29, 0x3B), radius=0.10)
textbox(s, Inches(1.05), Inches(5.62), Inches(6.7), Inches(1.1),
        [{"text": [("Réalisé par   ", {"size": 13, "color": RGBColor(0x94,0xA3,0xB8), "bold": True}),
                   ("Anas AIT ALI  &  Maryem EL MANSOURI", {"size": 15, "color": WHITE, "bold": True})],
          "space_after": 6},
         {"text": [("Encadré par   ", {"size": 13, "color": RGBColor(0x94,0xA3,0xB8), "bold": True}),
                   ("Prof. Bousselham", {"size": 15, "color": WHITE})],
          "space_after": 6},
         {"text": [("Module        ", {"size": 13, "color": RGBColor(0x94,0xA3,0xB8), "bold": True}),
                   ("Développement Web avec Django — 2025/2026", {"size": 13, "color": CLOUD})]}])

textbox(s, Inches(8.6), Inches(6.0), Inches(4), Inches(0.8),
        [{"text": "Projet de fin de module", "size": 14, "color": RGBColor(0x94,0xA3,0xB8),
          "align": PP_ALIGN.RIGHT, "italic": True},
         {"text": "Filières d'ingénieurs", "size": 14, "color": RGBColor(0x94,0xA3,0xB8),
          "align": PP_ALIGN.RIGHT}])
notes(s, "Bonjour. Nous présentons IncidentOps Campus, une plateforme Django "
        "de gestion des incidents informatiques que nous avons développée, "
        "sécurisée et déployée, avec une fonctionnalité d'IA intégrée. "
        "Je suis Anas, accompagné de Maryem.")


# =============================================================================
# SLIDE 2 — THE PROBLEM
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "Le constat")
title(s, "La gestion manuelle des incidents ne passe pas à l'échelle")
accent_bar(s)

pains = [
    ("✉", "Demandes éparpillées", "E-mails, appels, notes papier : des demandes se perdent."),
    ("⚠", "Aucune priorisation", "Impossible de distinguer l'urgent du secondaire."),
    ("↻", "Pas de suivi ni d'historique", "Qui traite quoi ? Où en est-on ? Personne ne sait."),
    ("⌖", "Charge mal répartie", "Certains techniciens saturent, d'autres non."),
    ("≡", "Pas de traçabilité", "Aucun audit des actions et des changements."),
    ("∆", "Zéro indicateur", "Le temps de résolution n'est jamais mesuré."),
]
x0, y0 = Inches(0.7), Inches(2.15)
cw, ch, gx, gy = Inches(3.85), Inches(1.45), Inches(0.18), Inches(0.22)
for i, (ic, h, d) in enumerate(pains):
    cx = x0 + (cw + gx) * (i % 3)
    cy = y0 + (ch + gy) * (i // 3)
    c = rect(s, cx, cy, cw, ch, SLATE_L, radius=0.10, shadow=True)
    textbox(s, cx + Inches(0.18), cy + Inches(0.12), Inches(0.7), Inches(0.7),
            [{"text": ic, "size": 26, "color": ROSE}])
    textbox(s, cx + Inches(0.85), cy + Inches(0.14), cw - Inches(1.0), ch - Inches(0.2),
            [{"text": h, "size": 15, "color": INK, "bold": True, "space_after": 2},
             {"text": d, "size": 11.5, "color": SLATE}])

box = rect(s, Inches(0.7), Inches(5.85), Inches(11.93), Inches(0.95), INDIGO_L,
           radius=0.10)
textbox(s, Inches(1.0), Inches(5.95), Inches(11.4), Inches(0.8),
        [{"text": [("Conséquence  ", {"size": 14, "color": INDIGO, "bold": True}),
                   ("un service IT subi plutôt que piloté — et des utilisateurs livrés à eux-mêmes.",
                    {"size": 15, "color": INK})], "anchor": MSO_ANCHOR.MIDDLE}],
        anchor=MSO_ANCHOR.MIDDLE)
footer(s)
notes(s, "Le point de départ : dans un campus, les pannes sont permanentes et "
        "variées. Traitées à la main, elles se perdent, ne sont pas priorisées, "
        "et on ne mesure rien. C'est exactement le problème que la plateforme résout.")


# =============================================================================
# SLIDE 3 — THE SOLUTION (one line + 3 pillars)
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "Notre réponse")
title(s, "Une plateforme qui pilote tout le cycle de l'incident")
accent_bar(s)

textbox(s, Inches(0.7), Inches(1.95), Inches(12), Inches(0.7),
        [{"text": [("De la ", {"size": 18, "color": SLATE}),
                   ("déclaration", {"size": 18, "color": INDIGO, "bold": True}),
                   (" au ", {"size": 18, "color": SLATE}),
                   ("pilotage", {"size": 18, "color": INDIGO, "bold": True}),
                   (", en passant par la ", {"size": 18, "color": SLATE}),
                   ("classification IA", {"size": 18, "color": INDIGO, "bold": True}),
                   (" et l'", {"size": 18, "color": SLATE}),
                   ("affectation automatique", {"size": 18, "color": INDIGO, "bold": True}),
                   (".", {"size": 18, "color": SLATE})]}])

pillars = [
    ("⚡", "Intelligent", INDIGO,
     ["Classification auto (catégorie + priorité)",
      "Suggestion de service & délai estimé",
      "Affectation au bon technicien"]),
    ("⛉", "Industrialisé", EMERALD,
     ["Conteneurisé avec Docker Compose",
      "CI/CD GitHub Actions + scan Trivy",
      "Nginx + Gunicorn + PostgreSQL"]),
    ("⛨", "Sécurisé", AMBER,
     ["Accès au niveau du rôle ET de la ligne",
      "CSRF, uploads contrôlés, secrets en .env",
      "Durcissement production (HSTS, cookies)"]),
]
x0, y0 = Inches(0.7), Inches(2.95)
cw, gx = Inches(3.85), Inches(0.19)
for i, (ic, h, col, items) in enumerate(pillars):
    cx = x0 + (cw + gx) * i
    c = rect(s, cx, y0, cw, Inches(3.5), WHITE, line=CLOUD, line_w=1,
             radius=0.06, shadow=True)
    top = rect(s, cx, y0, cw, Inches(0.12), col, shape=MSO_SHAPE.RECTANGLE)
    badge = rect(s, cx + Inches(0.3), y0 + Inches(0.35), Inches(0.85), Inches(0.85),
                 col, radius=0.22)
    shape_text(badge, [{"text": ic, "size": 30, "color": WHITE, "bold": True}])
    textbox(s, cx + Inches(0.3), y0 + Inches(1.35), cw - Inches(0.6), Inches(0.5),
            [{"text": h, "size": 22, "color": INK, "bold": True}])
    textbox(s, cx + Inches(0.3), y0 + Inches(1.95), cw - Inches(0.55), Inches(1.5),
            [{"text": it, "size": 13, "color": SLATE, "bullet": True,
              "bullet_color": col, "space_after": 7} for it in items])
footer(s)
notes(s, "Notre réponse tient en une phrase et trois piliers : la plateforme est "
        "intelligente grâce à l'IA, industrialisée par le DevOps, et sécurisée par "
        "construction. Ces trois axes structurent toute la présentation.")


# =============================================================================
# SLIDE 4 — ACTORS
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "Les acteurs")
title(s, "Quatre rôles, des permissions strictement cloisonnées")
accent_bar(s)

actors = [
    ("Visiteur", SLATE, "Non authentifié",
     ["Page d'accueil", "Créer un compte", "Se connecter"]),
    ("Utilisateur", SKY, "Déclare les incidents",
     ["Déclarer un ticket", "Suivre / commenter", "Joindre un fichier"]),
    ("Technicien", INDIGO, "Traite les incidents",
     ["Tickets affectés", "Changer le statut", "Proposer la solution"]),
    ("Administrateur", EMERALD, "Pilote la plateforme",
     ["Gérer comptes & catégories", "Affecter les tickets", "Stats & rapports"]),
]
x0, y0 = Inches(0.7), Inches(2.15)
cw, gx = Inches(2.93), Inches(0.12)
for i, (name, col, sub, items) in enumerate(actors):
    cx = x0 + (cw + gx) * i
    c = rect(s, cx, y0, cw, Inches(3.7), WHITE, line=CLOUD, line_w=1,
             radius=0.06, shadow=True)
    head = rect(s, cx, y0, cw, Inches(1.0), col, radius=0.06)
    # square off bottom of header by overlaying
    rect(s, cx, y0 + Inches(0.5), cw, Inches(0.5), col, shape=MSO_SHAPE.RECTANGLE)
    shape_text(head, [{"text": name, "size": 18, "color": WHITE, "bold": True},
                      {"text": sub, "size": 11, "color": WHITE}])
    textbox(s, cx + Inches(0.28), y0 + Inches(1.25), cw - Inches(0.5), Inches(2.3),
            [{"text": it, "size": 13.5, "color": SLATE, "bullet": True,
              "bullet_color": col, "space_after": 9} for it in items])
    # arrow between actors (inheritance)
    if i < 3:
        arrow(s, cx + cw, y0 + Inches(1.85),
              cx + cw + gx, y0 + Inches(1.85), CLOUD, 2)

textbox(s, Inches(0.7), Inches(6.1), Inches(12), Inches(0.6),
        [{"text": [("Héritage par spécialisation : ", {"size": 14, "color": INDIGO, "bold": True}),
                   ("le technicien a les droits de l'utilisateur, l'administrateur ceux du technicien.",
                    {"size": 14, "color": SLATE})]}])
footer(s)
notes(s, "Quatre acteurs. Le point clé : les rôles s'emboîtent par héritage, mais "
        "les permissions restent cloisonnées. Un utilisateur ne voit que SES tickets "
        "— ce contrôle est appliqué côté serveur, on y revient sur la slide sécurité.")


# =============================================================================
# SLIDE 5 — DEPLOYMENT ARCHITECTURE (diagram)
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "Architecture — comment c'est construit")
title(s, "Trois services conteneurisés, orchestrés par Docker Compose")
accent_bar(s)

# browser
def node(x, y, w, h, lines, fill, line=None, lw=1.2, radius=0.10, shadow=True):
    sp = rect(s, x, y, w, h, fill, line=line, line_w=lw, radius=radius, shadow=shadow)
    shape_text(sp, lines)
    return sp

cy = Inches(3.1)
nh = Inches(1.15)
brow = node(Inches(0.7), cy, Inches(1.9), nh,
            [{"text": "Navigateur", "size": 15, "color": INK, "bold": True},
             {"text": "HTTP / HTTPS", "size": 11, "color": SLATE}], WHITE,
            line=SLATE, lw=1.2)

# compose container
comp = rect(s, Inches(3.05), Inches(2.1), Inches(9.55), Inches(3.6), None,
            line=INDIGO, line_w=1.6, radius=0.05)
textbox(s, Inches(3.25), Inches(2.18), Inches(4), Inches(0.4),
        [{"text": "DOCKER COMPOSE", "size": 12, "color": INDIGO, "bold": True}])

ngx = node(Inches(3.45), cy, Inches(2.1), nh,
           [{"text": "Nginx  :80", "size": 15, "color": INK, "bold": True},
            {"text": "reverse proxy", "size": 11, "color": SLATE},
            {"text": "static / media", "size": 11, "color": SLATE}],
           RGBColor(0xEC, 0xFD, 0xF5), line=EMERALD, lw=1.4)
web = node(Inches(6.05), cy, Inches(2.35), nh,
           [{"text": "web — Gunicorn", "size": 15, "color": INK, "bold": True},
            {"text": "Django 5 · 3 workers", "size": 11, "color": SLATE},
            {"text": ":8000", "size": 11, "color": SLATE}],
           INDIGO_L, line=INDIGO, lw=1.4)
db = node(Inches(8.95), cy, Inches(2.1), nh,
          [{"text": "db", "size": 15, "color": INK, "bold": True},
           {"text": "PostgreSQL 16", "size": 12, "color": SKY}],
          RGBColor(0xEF, 0xF6, 0xFF), line=SKY, lw=1.4)

# volumes row
vy = Inches(4.85)
vol_static = node(Inches(3.45), vy, Inches(2.1), Inches(0.65),
                  [{"text": "volume · static", "size": 11.5, "color": SLATE}],
                  SLATE_L, shadow=False)
vol_media = node(Inches(6.05), vy, Inches(2.35), Inches(0.65),
                 [{"text": "volume · media", "size": 11.5, "color": SLATE}],
                 SLATE_L, shadow=False)
vol_pg = node(Inches(8.95), vy, Inches(2.1), Inches(0.65),
              [{"text": "volume · pgdata", "size": 11.5, "color": SKY}],
              RGBColor(0xEF, 0xF6, 0xFF), shadow=False)

arrow(s, Inches(2.6), cy + Inches(0.55), Inches(3.45), cy + Inches(0.55), SLATE, 2)
arrow(s, Inches(5.55), cy + Inches(0.55), Inches(6.05), cy + Inches(0.55), SLATE, 2)
arrow(s, Inches(8.4), cy + Inches(0.55), Inches(8.95), cy + Inches(0.55), SLATE, 2)
arrow(s, Inches(4.5), cy + nh, Inches(4.5), vy, CLOUD, 1.4)
arrow(s, Inches(7.2), cy + nh, Inches(7.2), vy, CLOUD, 1.4)
arrow(s, Inches(10.0), cy + nh, Inches(10.0), vy, CLOUD, 1.4)
textbox(s, Inches(5.5), cy - Inches(0.05), Inches(0.9), Inches(0.3),
        [{"text": "proxy", "size": 9, "color": SLATE, "align": PP_ALIGN.CENTER}])
textbox(s, Inches(8.35), cy - Inches(0.05), Inches(0.7), Inches(0.3),
        [{"text": "SQL", "size": 9, "color": SLATE, "align": PP_ALIGN.CENTER}])

# build note
bn = rect(s, Inches(0.7), Inches(6.15), Inches(11.93), Inches(0.85), SLATE_L, radius=0.10)
textbox(s, Inches(1.0), Inches(6.24), Inches(11.4), Inches(0.7),
        [{"text": [("Build  ", {"size": 13, "color": INDIGO, "bold": True}),
                   ("Dockerfile multi-étapes (python:3.11-slim) · utilisateur non-root · "
                    "entrypoint = migrations + entraînement IA + Gunicorn",
                    {"size": 13, "color": SLATE})], "anchor": MSO_ANCHOR.MIDDLE}],
        anchor=MSO_ANCHOR.MIDDLE)
footer(s)
notes(s, "Voici comment c'est construit. Le navigateur parle à Nginx, qui sert les "
        "fichiers statiques et fait proxy vers Gunicorn qui exécute Django ; "
        "PostgreSQL persiste les données. Tout est conteneurisé et orchestré par "
        "Docker Compose, avec des volumes pour ne rien perdre. L'image tourne en "
        "non-root et l'entrypoint applique migrations et entraînement IA au démarrage.")


# =============================================================================
# SLIDE 6 — MODULAR ARCHITECTURE
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "Architecture — le code")
title(s, "Neuf applications Django, un domaine métier chacune")
accent_bar(s)

apps = [
    ("accounts", "utilisateurs · rôles · profils", INDIGO),
    ("categories", "catégories · mots-clés", SKY),
    ("tickets", "incidents · statuts · historique", INDIGO),
    ("technicians", "spécialités · auto-affectation", INDIGO),
    ("ai_classifier", "moteur IA · entraînement", AMBER),
    ("dashboard", "KPIs · graphiques", EMERALD),
    ("notifications", "in-app · email", SLATE),
    ("knowledge_base", "articles · recherche", SLATE),
    ("reports", "export CSV · PDF", SLATE),
]
# project node at top
proj = rect(s, Inches(4.9), Inches(2.0), Inches(3.5), Inches(0.85), INK, radius=0.12,
            shadow=True)
shape_text(proj, [{"text": "incidentops_project", "size": 16, "color": WHITE, "bold": True},
                  {"text": "settings · urls · wsgi", "size": 11, "color": CLOUD}])

x0, y0 = Inches(0.7), Inches(3.25)
cw, ch, gx, gy = Inches(3.85), Inches(1.0), Inches(0.19), Inches(0.2)
for i, (name, sub, col) in enumerate(apps):
    cx = x0 + (cw + gx) * (i % 3)
    cyy = y0 + (ch + gy) * (i // 3)
    c = rect(s, cx, cyy, cw, ch, WHITE, line=CLOUD, line_w=1, radius=0.08, shadow=True)
    rect(s, cx, cyy + Inches(0.12), Pt(5), ch - Inches(0.24), col,
         shape=MSO_SHAPE.RECTANGLE)
    textbox(s, cx + Inches(0.28), cyy + Inches(0.12), cw - Inches(0.45), ch - Inches(0.2),
            [{"text": name, "size": 16, "color": INK, "bold": True,
              "font": "Consolas", "space_after": 2},
             {"text": sub, "size": 12, "color": SLATE}])
footer(s)
notes(s, "Côté code, le découpage Django classique : chaque application encapsule "
        "un domaine — comptes, catégories, tickets, techniciens, IA, tableaux de "
        "bord… Ça reste lisible, testable et réutilisable. Le cœur, c'est tickets, "
        "qui s'appuie sur categories et technicians.")


# =============================================================================
# SLIDE 7 — TICKET LIFECYCLE
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "Le cœur du produit")
title(s, "Le cycle de vie d'un ticket, de A à Z")
accent_bar(s)

states = [
    ("Ouvert", SKY), ("En attente\nd'affectation", SLATE), ("Affecté", INDIGO),
    ("En cours", INDIGO), ("Résolu", EMERALD), ("Fermé", SLATE),
]
x0 = Inches(0.7); y = Inches(2.55)
bw, bh, gap = Inches(1.78), Inches(0.95), Inches(0.32)
prev = None
for i, (nm, col) in enumerate(states):
    cx = x0 + (bw + gap) * i
    sp = rect(s, cx, y, bw, bh, WHITE, line=col, line_w=1.8, radius=0.18, shadow=True)
    shape_text(sp, [{"text": nm, "size": 13.5, "color": INK, "bold": True}])
    if prev is not None:
        arrow(s, prev, y + bh / 2, cx, y + bh / 2, SLATE, 2)
    prev = cx + bw
# label for auto/manual
textbox(s, x0 + (bw + gap) * 1 + Inches(0.1), y - Inches(0.35), Inches(2), Inches(0.3),
        [{"text": "auto / manuel", "size": 10, "color": INDIGO, "align": PP_ALIGN.CENTER, "italic": True}])

# side branches
wi = rect(s, x0 + (bw + gap) * 3, y + Inches(1.55), bw, Inches(0.8),
          AMBER, line=None, radius=0.18, shadow=True)
shape_text(wi, [{"text": "En attente\nd'information", "size": 12, "color": WHITE, "bold": True}])
arrow(s, x0 + (bw + gap) * 3 + bw / 2, y + bh, x0 + (bw + gap) * 3 + bw / 2,
      y + Inches(1.55), AMBER, 1.6)
canc = rect(s, x0, y + Inches(1.55), bw, Inches(0.8), ROSE, radius=0.18, shadow=True)
shape_text(canc, [{"text": "Annulé", "size": 13, "color": WHITE, "bold": True}])
arrow(s, x0 + bw / 2, y + bh, x0 + bw / 2, y + Inches(1.55), ROSE, 1.6)

# at each step what happens
steps = [
    ("1", "Déclaration", "L'utilisateur décrit le problème."),
    ("2", "Classification IA", "Catégorie, priorité, service, délai."),
    ("3", "Affectation", "Routage vers le technicien adéquat."),
    ("4", "Traitement", "Commentaires, notes internes, audit."),
    ("5", "Résolution & clôture", "Temps de résolution mesuré."),
]
x0, sy = Inches(0.7), Inches(4.75)
cw = Inches(2.32)
for i, (n, h, d) in enumerate(steps):
    cx = x0 + (cw + Inches(0.07)) * i
    badge = rect(s, cx, sy, Inches(0.5), Inches(0.5), INDIGO, radius=0.5)
    shape_text(badge, [{"text": n, "size": 16, "color": WHITE, "bold": True}])
    textbox(s, cx, sy + Inches(0.6), cw, Inches(1.4),
            [{"text": h, "size": 13.5, "color": INK, "bold": True, "space_after": 2},
             {"text": d, "size": 11, "color": SLATE}])
footer(s)
notes(s, "Voici le parcours complet, qui est vraiment le cœur du produit. Huit "
        "statuts au total, avec des branches pour l'attente d'information et "
        "l'annulation. En dessous, ce qui se passe à chaque étape — et l'étape 2, "
        "la classification IA, est notre valeur ajoutée.")


# =============================================================================
# SLIDE 8 — AI (the differentiator) + screenshot
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "La fonctionnalité différenciante")
title(s, "Une IA qui classe, priorise et estime — dès la saisie")
accent_bar(s)

# left: layered engine
textbox(s, Inches(0.7), Inches(2.0), Inches(6), Inches(0.4),
        [{"text": "Un moteur en 3 couches (scikit-learn)", "size": 16,
          "color": INK, "bold": True}])
layers = [
    ("1 · Baseline mots-clés", "zéro donnée requise — toujours disponible", SLATE),
    ("2 · TF-IDF + Régression logistique", "catégorie + priorité depuis le texte", INDIGO),
    ("3 · Random Forest (dataset 1 200)", "estimation du délai de résolution", AMBER),
]
y = Inches(2.55)
for nm, sub, col in layers:
    c = rect(s, Inches(0.7), y, Inches(5.7), Inches(0.92), WHITE, line=CLOUD,
             line_w=1, radius=0.10, shadow=True)
    rect(s, Inches(0.7), y, Pt(6), Inches(0.92), col, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, Inches(0.95), y + Inches(0.1), Inches(5.3), Inches(0.75),
            [{"text": nm, "size": 14.5, "color": INK, "bold": True, "space_after": 1},
             {"text": sub, "size": 12, "color": SLATE}])
    y += Inches(1.06)

textbox(s, Inches(0.7), Inches(5.95), Inches(6), Inches(1.0),
        [{"text": [("Dégradation gracieuse : ", {"size": 12.5, "color": EMERALD, "bold": True}),
                   ("sans modèle entraîné, le moteur bascule sur les mots-clés.",
                    {"size": 12.5, "color": SLATE})], "space_after": 5},
         {"text": [("Pipeline : ", {"size": 12.5, "color": INDIGO, "bold": True}),
                   ("titre+description → catégorie/priorité → service + délai → affectation.",
                    {"size": 12.5, "color": SLATE})]}])

# right: screenshot of suggestion
pic = IMG / "03-nouveau-ticket.png"
if pic.exists():
    frame = rect(s, Inches(6.75), Inches(2.0), Inches(5.9), Inches(4.0), WHITE,
                 line=CLOUD, line_w=1, radius=0.04, shadow=True)
    s.shapes.add_picture(str(pic), Inches(6.9), Inches(2.15), width=Inches(5.6))
textbox(s, Inches(6.75), Inches(6.05), Inches(5.9), Inches(0.5),
        [{"text": "Suggestion de l'IA en direct dans le formulaire de déclaration.",
          "size": 11.5, "color": SLATE, "italic": True, "align": PP_ALIGN.CENTER}])
footer(s)
notes(s, "L'IA est notre fonctionnalité différenciante. Trois couches : une "
        "baseline mots-clés qui marche sans données, des modèles texte TF-IDF + "
        "régression logistique pour catégorie et priorité, et un Random Forest sur "
        "1200 incidents pour le délai. À droite, on voit la suggestion s'afficher "
        "en direct quand l'utilisateur saisit son problème. S'il n'y a pas de "
        "modèle, on retombe proprement sur les mots-clés.")


# =============================================================================
# SLIDE 9 — AUTO-ASSIGNMENT
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "Le bon ticket au bon technicien")
title(s, "Affectation automatique, simple et explicable")
accent_bar(s)

# three-step funnel
funnel = [
    ("Disponibles & non saturés", "on écarte les techniciens hors capacité", SLATE_L, SLATE),
    ("Spécialisés dans la catégorie", "réseau → Network Team, sécurité → Security Team…", INDIGO_L, INDIGO),
    ("Le moins chargé l'emporte", "équilibrage par ratio de charge", RGBColor(0xEC,0xFD,0xF5), EMERALD),
]
y = Inches(2.3)
for i, (h, d, fill, col) in enumerate(funnel):
    w = Inches(9.0 - i * 1.4)
    x = Inches(0.7)
    c = rect(s, x, y, w, Inches(1.05), fill, radius=0.10, shadow=True)
    rect(s, x, y, Pt(6), Inches(1.05), col, shape=MSO_SHAPE.RECTANGLE)
    badge = rect(s, x + Inches(0.25), y + Inches(0.27), Inches(0.5), Inches(0.5), col, radius=0.5)
    shape_text(badge, [{"text": str(i + 1), "size": 16, "color": WHITE, "bold": True}])
    textbox(s, x + Inches(1.0), y + Inches(0.16), w - Inches(1.2), Inches(0.8),
            [{"text": h, "size": 16, "color": INK, "bold": True, "space_after": 1},
             {"text": d, "size": 12.5, "color": SLATE}])
    if i < 2:
        arrow(s, x + Inches(0.4), y + Inches(1.05), x + Inches(0.4), y + Inches(1.25), col, 2)
    y += Inches(1.25)

# right call-out
co = rect(s, Inches(10.0), Inches(2.3), Inches(2.63), Inches(3.55), INK, radius=0.08, shadow=True)
textbox(s, Inches(10.2), Inches(2.5), Inches(2.3), Inches(3.2),
        [{"text": "auto_assign()", "size": 15, "color": RGBColor(0xA5,0xB4,0xFC),
          "bold": True, "font": "Consolas", "space_after": 8},
         {"text": "Capacity-aware", "size": 13, "color": WHITE, "bold": True, "space_after": 3},
         {"text": "Aucune boîte noire : chaque décision est traçable.",
          "size": 12, "color": CLOUD, "space_after": 8},
         {"text": "Source de vérité unique : la catégorie porte mots-clés ET service.",
          "size": 12, "color": CLOUD}])
footer(s)
notes(s, "L'affectation est volontairement simple et explicable, pas une boîte "
        "noire. Trois filtres : disponibilité et capacité, puis spécialité de "
        "catégorie, puis le moins chargé. Détail d'architecture qu'on aime : la "
        "catégorie est l'unique source de vérité — elle porte à la fois les "
        "mots-clés de l'IA et le service d'affectation.")


# =============================================================================
# SLIDE 10 — SECURITY
# =============================================================================
s = slide(); bg(s, INK)
textbox(s, Inches(0.7), Inches(0.55), Inches(8), Inches(0.4),
        [{"text": "SÉCURITÉ PAR CONSTRUCTION", "size": 13, "color": RGBColor(0xA5,0xB4,0xFC), "bold": True}])
textbox(s, Inches(0.7), Inches(0.95), Inches(12), Inches(1),
        [{"text": "Des incidents peuvent contenir des données sensibles",
          "size": 31, "color": WHITE, "bold": True}])
rect(s, Inches(0.7), Inches(1.8), Inches(1.1), Pt(4), RGBColor(0xA5,0xB4,0xFC),
     shape=MSO_SHAPE.RECTANGLE)

secs = [
    ("Accès au niveau ligne", "for_user() filtre chaque requête selon le rôle."),
    ("Permissions côté serveur", "décorateurs & mixins — jamais côté client."),
    ("CSRF + validation serveur", "tous les formulaires protégés et validés."),
    ("Uploads contrôlés", "taille max 5 Mo + liste blanche d'extensions."),
    ("Secrets en .env", "jamais committés ; gitignore strict."),
    ("Durcissement production", "HSTS, cookies sécurisés, nosniff, SSL, non-root."),
]
x0, y0 = Inches(0.7), Inches(2.25)
cw, ch, gx, gy = Inches(3.85), Inches(1.35), Inches(0.19), Inches(0.22)
for i, (h, d) in enumerate(secs):
    cx = x0 + (cw + gx) * (i % 3)
    cyy = y0 + (ch + gy) * (i // 3)
    c = rect(s, cx, cyy, cw, ch, RGBColor(0x1E, 0x29, 0x3B), radius=0.10)
    textbox(s, cx + Inches(0.25), cyy + Inches(0.15), Inches(0.6), Inches(0.6),
            [{"text": "✓", "size": 22, "color": EMERALD, "bold": True}])
    textbox(s, cx + Inches(0.8), cyy + Inches(0.16), cw - Inches(1.0), ch - Inches(0.25),
            [{"text": h, "size": 14.5, "color": WHITE, "bold": True, "space_after": 2},
             {"text": d, "size": 11.5, "color": CLOUD}])
textbox(s, Inches(0.7), Inches(6.7), Inches(12), Inches(0.4),
        [{"text": "Interdits absolus : mots de passe en clair · publication du .env sur GitHub",
          "size": 13, "color": RGBColor(0xFB,0xBF,0x24), "bold": True}])
N[0] += 1; page_num(s, N[0])
notes(s, "La sécurité est traitée par construction, pas en option. Le point fort, "
        "c'est le contrôle d'accès au niveau de la ligne : for_user filtre le "
        "queryset, donc impossible pour un utilisateur de voir les tickets d'un "
        "autre. Ajoutez CSRF, uploads contrôlés, secrets en .env, et un "
        "durcissement complet en production. Deux interdits absolus en bas.")


# =============================================================================
# SLIDE 11 — CI/CD
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "DevOps")
title(s, "Chaque push validé, construit et scanné automatiquement")
accent_bar(s)

# pipeline
steps = [
    ("Push", "main / PR", INK),
    ("Lint", "ruff", SLATE),
    ("Migrations", "PostgreSQL", SLATE),
    ("Tests", "Django", SLATE),
    ("Check", "--deploy", SLATE),
]
x0 = Inches(0.7); y = Inches(2.5)
bw, bh, gap = Inches(2.05), Inches(1.0), Inches(0.32)
prev = None
for i, (h, sub, col) in enumerate(steps):
    cx = x0 + (bw + gap) * i
    sp = rect(s, cx, y, bw, bh, WHITE if col != INK else INK, line=col if col != INK else None,
              line_w=1.4, radius=0.10, shadow=True)
    shape_text(sp, [{"text": h, "size": 15, "color": WHITE if col == INK else INK, "bold": True},
                    {"text": sub, "size": 11, "color": CLOUD if col == INK else SLATE}])
    if prev is not None:
        arrow(s, prev, y + bh / 2, cx, y + bh / 2, SLATE, 2)
    prev = cx + bw

# second row: build & scan
y2 = Inches(4.4)
build = rect(s, Inches(3.07), y2, Inches(2.05), bh, RGBColor(0xEC,0xFD,0xF5),
             line=EMERALD, line_w=1.4, radius=0.10, shadow=True)
shape_text(build, [{"text": "Build image", "size": 15, "color": INK, "bold": True},
                   {"text": "Docker", "size": 11, "color": SLATE}])
ghcr = rect(s, Inches(0.7), y2, Inches(2.05), bh, INDIGO_L, line=INDIGO,
            line_w=1.4, radius=0.10, shadow=True)
shape_text(ghcr, [{"text": "Push GHCR", "size": 15, "color": INK, "bold": True},
                  {"text": "registry", "size": 11, "color": SLATE}])
trivy = rect(s, Inches(5.44), y2, Inches(2.05), bh, RGBColor(0xFEF,0x0,0x0) if False else RGBColor(0xFD,0xF6,0xE3),
             line=AMBER, line_w=1.4, radius=0.10, shadow=True)
shape_text(trivy, [{"text": "Scan Trivy", "size": 15, "color": INK, "bold": True},
                   {"text": "HIGH / CRITICAL", "size": 11, "color": SLATE}])
arrow(s, Inches(3.7), y, Inches(3.7), y2, SLATE, 1.8)
textbox(s, Inches(3.8), y + bh + Inches(0.08), Inches(3), Inches(0.3),
        [{"text": "si tests OK & branche main", "size": 10, "color": INDIGO, "italic": True}])
arrow(s, Inches(3.07), y2 + bh / 2, Inches(2.75), y2 + bh / 2, EMERALD, 1.8)
arrow(s, Inches(5.12), y2 + bh / 2, Inches(5.44), y2 + bh / 2, EMERALD, 1.8)

# right summary
co = rect(s, Inches(8.1), Inches(2.5), Inches(4.53), Inches(2.9), SLATE_L, radius=0.08)
textbox(s, Inches(8.35), Inches(2.7), Inches(4.1), Inches(2.6),
        [{"text": "Ce que la CI garantit", "size": 16, "color": INK, "bold": True, "space_after": 8},
         {"text": "Aucune régression ne part en prod", "size": 13.5, "color": SLATE,
          "bullet": True, "space_after": 7},
         {"text": "Migrations toujours cohérentes", "size": 13.5, "color": SLATE,
          "bullet": True, "space_after": 7},
         {"text": "Image versionnée & publiée (GHCR)", "size": 13.5, "color": SLATE,
          "bullet": True, "space_after": 7},
         {"text": "Vulnérabilités connues remontées (Trivy)", "size": 13.5, "color": SLATE,
          "bullet": True}])
footer(s)
notes(s, "Côté DevOps, GitHub Actions enchaîne lint, migrations sur un vrai "
        "PostgreSQL, tests et check de déploiement. Si tout passe sur main, on "
        "construit l'image, on la pousse sur GHCR et on la scanne avec Trivy. "
        "Résultat : aucune régression ne part en production.")


# =============================================================================
# SLIDE 12 — SCREENSHOTS GALLERY (admin)
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "L'application en images")
title(s, "Tableau de bord administrateur — piloter en un coup d'œil")
accent_bar(s)
pic = IMG / "06-dashboard-admin.png"
if pic.exists():
    rect(s, Inches(0.7), Inches(2.0), Inches(8.6), Inches(4.9), WHITE, line=CLOUD,
         line_w=1, radius=0.03, shadow=True)
    s.shapes.add_picture(str(pic), Inches(0.85), Inches(2.15), width=Inches(8.3))
# right kpi callouts
kpis = [("61", "incidents", INDIGO), ("28", "ouverts", SKY),
        ("6", "critiques", ROSE), ("159 h", "tps moyen", AMBER)]
y = Inches(2.1)
for v, lab, col in kpis:
    c = rect(s, Inches(9.6), y, Inches(3.05), Inches(1.05), WHITE, line=CLOUD,
             line_w=1, radius=0.10, shadow=True)
    rect(s, Inches(9.6), y, Pt(6), Inches(1.05), col, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, Inches(9.85), y + Inches(0.1), Inches(2.7), Inches(0.85),
            [{"text": v, "size": 26, "color": INK, "bold": True, "space_after": 0},
             {"text": lab, "size": 12, "color": SLATE}])
    y += Inches(1.2)
footer(s)
notes(s, "Quelques captures de l'application réelle, peuplée par notre commande de "
        "démonstration. Le tableau de bord admin : volumes, incidents critiques, "
        "temps moyen de résolution, et des graphiques Chart.js pour la tendance et "
        "la répartition par priorité.")


# =============================================================================
# SLIDE 13 — SCREENSHOTS GALLERY (user + ticket)
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "L'application en images")
title(s, "Côté utilisateur & technicien")
accent_bar(s)
shots = [
    (IMG / "02-dashboard-user.png", "Tableau de bord utilisateur"),
    (IMG / "04-ticket-detail.png", "Détail d'un ticket · analyse IA & historique"),
]
x = Inches(0.7)
for pic, cap in shots:
    if pic.exists():
        rect(s, x, Inches(2.1), Inches(5.95), Inches(3.6), WHITE, line=CLOUD,
             line_w=1, radius=0.03, shadow=True)
        s.shapes.add_picture(str(pic), x + Inches(0.13), Inches(2.23), width=Inches(5.7))
        textbox(s, x, Inches(5.85), Inches(5.95), Inches(0.5),
                [{"text": cap, "size": 12.5, "color": SLATE, "italic": True,
                  "align": PP_ALIGN.CENTER}])
    x += Inches(6.2)
footer(s)
notes(s, "À gauche, l'espace utilisateur avec ses KPIs personnels et ses derniers "
        "tickets. À droite, le détail d'un ticket : description, pièces jointes, "
        "commentaires, le panneau d'analyse IA et surtout l'historique d'audit de "
        "toutes les actions.")


# =============================================================================
# SLIDE 14 — CHALLENGES & PERSPECTIVES
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "Bilan")
title(s, "Difficultés surmontées & perspectives")
accent_bar(s)

left = rect(s, Inches(0.7), Inches(2.1), Inches(5.85), Inches(4.4), SLATE_L, radius=0.06)
textbox(s, Inches(1.0), Inches(2.3), Inches(5.3), Inches(0.5),
        [{"text": "Ce qu'on a résolu", "size": 18, "color": INK, "bold": True}])
challenges = [
    ("Démarrage à froid de l'IA", "baseline mots-clés + bascule automatique"),
    ("Cohérence IA / affectation", "la catégorie comme source unique"),
    ("Sécurité multi-rôles", "filtrage au niveau du queryset"),
    ("Dev SQLite vs prod PostgreSQL", "config pilotée par variables d'env"),
]
y = Inches(2.95)
for h, d in challenges:
    textbox(s, Inches(1.0), y, Inches(5.3), Inches(0.85),
            [{"text": [("✓  ", {"size": 14, "color": EMERALD, "bold": True}),
                       (h, {"size": 14.5, "color": INK, "bold": True})], "space_after": 1},
             {"text": d, "size": 12, "color": SLATE}])
    y += Inches(0.88)

right = rect(s, Inches(6.78), Inches(2.1), Inches(5.85), Inches(4.4), INDIGO_L, radius=0.06)
textbox(s, Inches(7.08), Inches(2.3), Inches(5.3), Inches(0.5),
        [{"text": "Et ensuite…", "size": 18, "color": INDIGO, "bold": True}])
future = [
    "Chatbot d'aide à la déclaration",
    "Suggestion de solution depuis la base de connaissances",
    "Détection d'incidents similaires / récurrents",
    "Prédiction plus fine du temps de résolution",
    "Déploiement continu vers une VM",
]
textbox(s, Inches(7.08), Inches(3.0), Inches(5.3), Inches(3.2),
        [{"text": f, "size": 14, "color": INK, "bullet": True, "space_after": 11}
         for f in future])
footer(s)
notes(s, "En bilan, quatre difficultés concrètes et comment on les a résolues — "
        "notamment le démarrage à froid de l'IA et la sécurité multi-rôles. À "
        "droite, les pistes d'évolution : chatbot, base de connaissances active, "
        "détection de récurrences, et déploiement continu.")


# =============================================================================
# SLIDE 15 — CLOSING
# =============================================================================
s = slide(); bg(s, INK)
chip = rect(s, Inches(5.7), Inches(1.6), Inches(1.9), Inches(1.9), INDIGO, radius=0.22)
shape_text(chip, [{"text": "Io", "size": 60, "color": WHITE, "bold": True}])
textbox(s, Inches(0.7), Inches(3.7), Inches(12), Inches(1),
        [{"text": "Merci de votre attention", "size": 40, "color": WHITE, "bold": True,
          "align": PP_ALIGN.CENTER}])
textbox(s, Inches(0.7), Inches(4.7), Inches(12), Inches(0.6),
        [{"text": "Questions & démonstration", "size": 20,
          "color": RGBColor(0xA5,0xB4,0xFC), "align": PP_ALIGN.CENTER}])
textbox(s, Inches(0.7), Inches(5.9), Inches(12), Inches(0.7),
        [{"text": "Anas AIT ALI   &   Maryem EL MANSOURI", "size": 16, "color": WHITE,
          "align": PP_ALIGN.CENTER, "bold": True},
         {"text": "Encadré par Prof. Bousselham · Développement Web avec Django · 2025/2026",
          "size": 13, "color": CLOUD, "align": PP_ALIGN.CENTER}])
notes(s, "Merci de votre attention. Nous sommes prêts pour vos questions et pour "
        "une démonstration live de la plateforme.")


out = Path(__file__).resolve().parent / "IncidentOps_Campus_presentation.pptx"
prs.save(str(out))
print("Saved:", out, "-", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
