# -*- coding: utf-8 -*-
"""Generate the IncidentOps Campus defense slide deck (16:9).

Follows the same narrative plan as the reference deck (Contexte → Objectifs →
Analyse des besoins → Architecture → Fonctionnalités → IA → Administration &
Sécurité → Déploiement CI/CD → Difficultés → Bilan), but with dedicated
sections on **GitHub Actions CI** and **deployment on AWS EC2 + Nginx**.

Diagrams (use-case, architecture, data model, lifecycle, EC2 topology, CI/CD
pipeline) are rendered separately by diagrams.py and embedded here as
pre-verified PNGs.
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.ns import qn

BASE = Path(__file__).resolve().parent.parent
IMG = BASE / "rapport" / "img"
DIAG = Path(__file__).resolve().parent / "diagrams"

# ---- palette ----------------------------------------------------------------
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
LILAC    = RGBColor(0xA5, 0xB4, 0xFC)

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
        for txt, ov in segs:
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
    cxn = s.shapes.add_connector(2, x1, y1, x2, y2)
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
    textbox(s, x, y, Inches(11), Inches(0.4),
            [{"text": text.upper(), "size": 13, "color": color, "bold": True}])


def title(s, text, y=Inches(0.95), color=INK, size=32, x=Inches(0.7),
          w=Inches(12)):
    textbox(s, x, y, w, Inches(1.0),
            [{"text": text, "size": size, "color": color, "bold": True,
              "font": FONT_H}])


def accent_bar(s, x=Inches(0.7), y=Inches(1.72), w=Inches(1.1)):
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


def fit(path, x, y, w, h):
    """Return (nx, ny, nw, nh) in EMU to fit image into the (x,y,w,h) box,
    preserving aspect ratio and centring it."""
    iw, ih = Image.open(path).size
    ar = iw / ih
    box_ar = w / h
    if ar >= box_ar:
        nw = w
        nh = int(w / ar)
    else:
        nh = h
        nw = int(h * ar)
    nx = int(x + (w - nw) / 2)
    ny = int(y + (h - nh) / 2)
    return nx, ny, nw, nh


def diagram_slide(kick, ttl, img_name, caption, note, area=None):
    s = slide(); bg(s, WHITE)
    kicker(s, kick)
    title(s, ttl)
    accent_bar(s)
    if area is None:
        ax, ay, aw, ah = Inches(0.7), Inches(2.05), Inches(11.93), Inches(4.35)
    else:
        ax, ay, aw, ah = area
    path = DIAG / img_name
    if path.exists():
        nx, ny, nw, nh = fit(str(path), int(ax), int(ay), int(aw), int(ah))
        pad = Inches(0.12)
        rect(s, nx - pad, ny - pad, nw + 2 * pad, nh + 2 * pad, WHITE,
             line=CLOUD, line_w=1, radius=0.03, shadow=True)
        s.shapes.add_picture(str(path), nx, ny, width=nw, height=nh)
    if caption:
        textbox(s, Inches(0.7), Inches(6.55), Inches(11.93), Inches(0.45),
                [{"text": caption, "size": 12, "color": SLATE, "italic": True,
                  "align": PP_ALIGN.CENTER}])
    footer(s)
    notes(s, note)
    return s


# =============================================================================
# SLIDE 1 — TITLE
# =============================================================================
s = slide(); bg(s, INK)
for i in range(9):
    rect(s, Inches(0.0 + i * 1.5), Inches(7.16), Inches(0.7), Inches(0.18),
         INDIGO, shape=MSO_SHAPE.RECTANGLE)

chip = rect(s, Inches(0.75), Inches(0.7), Inches(0.95), Inches(0.95), INDIGO,
            radius=0.22)
shape_text(chip, [{"text": "Io", "size": 30, "color": WHITE, "bold": True}])
textbox(s, Inches(1.85), Inches(0.78), Inches(9), Inches(0.9),
        [{"text": "IncidentOps Campus", "size": 22, "color": WHITE, "bold": True},
         {"text": "Plateforme Django de gestion des incidents informatiques",
          "size": 13, "color": CLOUD}])

textbox(s, Inches(0.75), Inches(2.45), Inches(11.8), Inches(2.2),
        [{"text": "Déclarer, classer et résoudre", "size": 44,
          "color": WHITE, "bold": True, "font": FONT_H, "line_spacing": 1.0},
         {"text": [("les incidents de votre campus, ", {"size": 44, "color": WHITE, "bold": True}),
                   ("intelligemment.", {"size": 44, "color": LILAC, "bold": True})],
          "line_spacing": 1.0}])

textbox(s, Inches(0.75), Inches(4.55), Inches(11.8), Inches(0.6),
        [{"text": "Django 5  ·  scikit-learn  ·  Docker  ·  Nginx  ·  GitHub Actions  ·  AWS EC2",
          "size": 15, "color": RGBColor(0xC7, 0xD2, 0xFE)}])

# three stat chips
stats = [("9", "applications Django"), ("3", "couches d'IA"), ("8", "statuts de ticket")]
sx = Inches(0.75)
for v, lab in stats:
    c = rect(s, sx, Inches(5.2), Inches(2.45), Inches(1.0),
             RGBColor(0x1E, 0x29, 0x3B), radius=0.12)
    textbox(s, sx + Inches(0.25), Inches(5.28), Inches(2.1), Inches(0.85),
            [{"text": v, "size": 24, "color": WHITE, "bold": True, "space_after": 0},
             {"text": lab, "size": 11, "color": CLOUD}])
    sx += Inches(2.62)

card = rect(s, Inches(0.75), Inches(6.45), Inches(8.3), Inches(0.85),
            RGBColor(0x1E, 0x29, 0x3B), radius=0.12)
textbox(s, Inches(1.0), Inches(6.5), Inches(8.0), Inches(0.75),
        [{"text": [("Réalisé par  ", {"size": 12, "color": RGBColor(0x94, 0xA3, 0xB8), "bold": True}),
                   ("Anas AIT ALI & Maryem EL MANSOURI", {"size": 13, "color": WHITE, "bold": True}),
                   ("    Encadré par  ", {"size": 12, "color": RGBColor(0x94, 0xA3, 0xB8), "bold": True}),
                   ("Prof. Bousselham", {"size": 13, "color": WHITE})],
          "anchor": MSO_ANCHOR.MIDDLE}], anchor=MSO_ANCHOR.MIDDLE)
textbox(s, Inches(9.3), Inches(6.45), Inches(3.3), Inches(0.85),
        [{"text": "Projet de fin de module", "size": 12, "color": RGBColor(0x94, 0xA3, 0xB8),
          "align": PP_ALIGN.RIGHT, "italic": True},
         {"text": "Développement Web · 2025/2026", "size": 12,
          "color": RGBColor(0x94, 0xA3, 0xB8), "align": PP_ALIGN.RIGHT}])
notes(s, "Bonjour. Nous présentons IncidentOps Campus, une plateforme Django de "
        "gestion des incidents informatiques que nous avons conçue, développée, "
        "sécurisée, déployée sur AWS EC2 et industrialisée avec GitHub Actions.")


# =============================================================================
# SLIDE 2 — PLAN
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "Plan de la présentation")
title(s, "Notre parcours en dix étapes")
accent_bar(s)

plan = [
    "Contexte & problématique", "Objectifs & périmètre",
    "Analyse des besoins", "Architecture technique",
    "Fonctionnalités utilisateur", "Intelligence artificielle",
    "Administration & sécurité", "Déploiement : EC2, Nginx & CI/CD",
    "Difficultés & solutions", "Bilan & perspectives",
]
x0, y0 = Inches(0.7), Inches(2.2)
cw, ch, gx, gy = Inches(5.95), Inches(0.82), Inches(0.22), Inches(0.18)
for i, t in enumerate(plan):
    cx = x0 + (cw + gx) * (i % 2)
    cy = y0 + (ch + gy) * (i // 2)
    rect(s, cx, cy, cw, ch, SLATE_L, radius=0.14, shadow=True)
    badge = rect(s, cx + Inches(0.16), cy + Inches(0.16), Inches(0.5), Inches(0.5),
                 INDIGO, radius=0.5)
    shape_text(badge, [{"text": str(i + 1), "size": 15, "color": WHITE, "bold": True}])
    textbox(s, cx + Inches(0.85), cy, cw - Inches(1.0), ch,
            [{"text": t, "size": 15, "color": INK, "bold": True,
              "anchor": MSO_ANCHOR.MIDDLE}], anchor=MSO_ANCHOR.MIDDLE)
footer(s)
notes(s, "Voici notre plan : du contexte et des objectifs à l'analyse des besoins, "
        "puis l'architecture, les fonctionnalités, l'IA, l'administration et la "
        "sécurité, et enfin le déploiement sur EC2 avec Nginx et l'intégration "
        "continue, avant le bilan.")


# =============================================================================
# SLIDE 3 — CONTEXTE & PROBLÉMATIQUE
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "1 · Contexte & problématique")
title(s, "La gestion manuelle des incidents ne passe pas à l'échelle")
accent_bar(s)

pains = [
    ("Demandes éparpillées", "E-mails, appels, notes papier : des demandes se perdent."),
    ("Aucune priorisation", "Impossible de distinguer l'urgent du secondaire."),
    ("Pas de suivi ni d'historique", "Qui traite quoi ? Où en est-on ? Personne ne sait."),
    ("Charge mal répartie", "Certains techniciens saturent, d'autres non."),
    ("Pas de traçabilité", "Aucun audit des actions et des changements."),
    ("Zéro indicateur", "Le temps de résolution n'est jamais mesuré."),
]
x0, y0 = Inches(0.7), Inches(2.1)
cw, ch, gx, gy = Inches(3.85), Inches(1.4), Inches(0.18), Inches(0.22)
for i, (h, d) in enumerate(pains):
    cx = x0 + (cw + gx) * (i % 3)
    cy = y0 + (ch + gy) * (i // 3)
    rect(s, cx, cy, cw, ch, SLATE_L, radius=0.10, shadow=True)
    rect(s, cx, cy + Inches(0.14), Pt(5), ch - Inches(0.28), ROSE,
         shape=MSO_SHAPE.RECTANGLE)
    textbox(s, cx + Inches(0.28), cy + Inches(0.16), cw - Inches(0.45), ch - Inches(0.25),
            [{"text": h, "size": 15, "color": INK, "bold": True, "space_after": 3},
             {"text": d, "size": 11.5, "color": SLATE}])

box = rect(s, Inches(0.7), Inches(5.8), Inches(11.93), Inches(1.0), INDIGO_L,
           radius=0.10)
textbox(s, Inches(1.0), Inches(5.9), Inches(11.4), Inches(0.85),
        [{"text": [("Problématique  ", {"size": 14, "color": INDIGO, "bold": True}),
                   ("concevoir, sécuriser et déployer une plateforme moderne qui "
                    "centralise, priorise et trace chaque incident — et oriente "
                    "automatiquement vers le bon technicien.",
                    {"size": 15, "color": INK})], "anchor": MSO_ANCHOR.MIDDLE}],
        anchor=MSO_ANCHOR.MIDDLE)
footer(s)
notes(s, "Le point de départ : dans un campus, les pannes sont permanentes et "
        "variées. Traitées à la main, elles se perdent, ne sont pas priorisées, "
        "et rien n'est mesuré. La problématique en bas résume notre mission.")


# =============================================================================
# SLIDE 4 — OBJECTIFS & PÉRIMÈTRE
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "2 · Objectifs & périmètre")
title(s, "Transformer le besoin en plateforme complète et déployée")
accent_bar(s)

objs = [
    ("Architecture Django modulaire", "9 applications, un domaine métier chacune"),
    ("Cycle de vie complet du ticket", "8 statuts, commentaires, pièces jointes, audit"),
    ("Affectation intelligente", "manuelle ou automatique vers le bon technicien"),
    ("IA intégrée", "classification catégorie + priorité, délai estimé"),
    ("Administration & reporting", "tableaux de bord par rôle, exports CSV / PDF"),
    ("Industrialisation", "Docker, CI/CD GitHub Actions, déploiement EC2 + Nginx"),
]
x0, y0 = Inches(0.7), Inches(2.15)
cw, ch, gx, gy = Inches(5.95), Inches(1.1), Inches(0.22), Inches(0.2)
for i, (h, d) in enumerate(objs):
    cx = x0 + (cw + gx) * (i % 2)
    cy = y0 + (ch + gy) * (i // 2)
    rect(s, cx, cy, cw, ch, WHITE, line=CLOUD, line_w=1, radius=0.08, shadow=True)
    badge = rect(s, cx + Inches(0.22), cy + Inches(0.3), Inches(0.5), Inches(0.5),
                 EMERALD, radius=0.5)
    shape_text(badge, [{"text": "✓", "size": 17, "color": WHITE, "bold": True}])
    textbox(s, cx + Inches(0.95), cy + Inches(0.16), cw - Inches(1.1), ch - Inches(0.25),
            [{"text": h, "size": 15, "color": INK, "bold": True, "space_after": 2},
             {"text": d, "size": 12, "color": SLATE}])
textbox(s, Inches(0.7), Inches(6.55), Inches(11.93), Inches(0.5),
        [{"text": [("Résultat attendu  ", {"size": 13.5, "color": INDIGO, "bold": True}),
                   ("une expérience fluide pour l'utilisateur et un service IT "
                    "réellement piloté, exploitable en production.",
                    {"size": 13.5, "color": SLATE})]}])
footer(s)
notes(s, "Nos objectifs couvrent toute la chaîne : une architecture modulaire, le "
        "cycle de vie complet du ticket, l'affectation intelligente, l'IA, "
        "l'administration et surtout l'industrialisation — Docker, CI/CD et "
        "déploiement EC2, sur lesquels nous reviendrons en détail.")


# =============================================================================
# SLIDE 5 — ANALYSE DES BESOINS (acteurs)
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "3 · Analyse des besoins")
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
     ["Comptes & catégories", "Affecter les tickets", "Stats & rapports"]),
]
x0, y0 = Inches(0.7), Inches(2.15)
cw, gx = Inches(2.93), Inches(0.12)
for i, (name, col, sub, items) in enumerate(actors):
    cx = x0 + (cw + gx) * i
    rect(s, cx, y0, cw, Inches(3.6), WHITE, line=CLOUD, line_w=1, radius=0.06,
         shadow=True)
    head = rect(s, cx, y0, cw, Inches(1.0), col, radius=0.06)
    rect(s, cx, y0 + Inches(0.5), cw, Inches(0.5), col, shape=MSO_SHAPE.RECTANGLE)
    shape_text(head, [{"text": name, "size": 18, "color": WHITE, "bold": True},
                      {"text": sub, "size": 11, "color": WHITE}])
    textbox(s, cx + Inches(0.28), y0 + Inches(1.25), cw - Inches(0.5), Inches(2.2),
            [{"text": it, "size": 13.5, "color": SLATE, "bullet": True,
              "bullet_color": col, "space_after": 9} for it in items])
    if i < 3:
        arrow(s, cx + cw, y0 + Inches(1.8), cx + cw + gx, y0 + Inches(1.8), CLOUD, 2)

textbox(s, Inches(0.7), Inches(6.0), Inches(11.93), Inches(0.9),
        [{"text": [("Héritage par spécialisation : ", {"size": 14, "color": INDIGO, "bold": True}),
                   ("le technicien a les droits de l'utilisateur, l'administrateur ceux du technicien.",
                    {"size": 14, "color": SLATE})], "space_after": 3},
         {"text": [("Parcours : ", {"size": 14, "color": INDIGO, "bold": True}),
                   ("accueil → déclaration → classification IA → affectation → traitement → résolution.",
                    {"size": 14, "color": SLATE})]}])
footer(s)
notes(s, "Quatre acteurs qui s'emboîtent par héritage, mais avec des permissions "
        "strictement cloisonnées : un utilisateur ne voit que SES tickets. Le "
        "diagramme de cas d'utilisation à la slide suivante détaille ce que "
        "chaque rôle peut faire.")


# =============================================================================
# SLIDE 6 — USE-CASE DIAGRAM
# =============================================================================
diagram_slide(
    "3 · Analyse des besoins",
    "Diagramme de cas d'utilisation",
    "diag_usecase.png",
    "Chaque acteur hérite des cas du précédent ; la déclaration d'un incident inclut la classification par l'IA.",
    "Voici le diagramme de cas d'utilisation. Les acteurs sont à gauche avec leur "
    "arbre d'héritage. Chaque rôle n'ajoute que ses nouveaux cas. Point clé : "
    "« Déclarer un incident » inclut « Classifier (IA) » — l'IA s'exécute "
    "automatiquement dès la saisie.")


# =============================================================================
# SLIDE 7 — ARCHITECTURE TECHNIQUE
# =============================================================================
diagram_slide(
    "4 · Architecture technique",
    "Une architecture Django MTV en couches, 9 applications spécialisées",
    "diag_architecture.png",
    "Client → Nginx → Gunicorn → Django (9 apps) → PostgreSQL · volumes · modèles ML. Backend Django 5, frontend Templates + Tailwind + Alpine + Chart.js.",
    "Côté architecture, quatre couches : le navigateur, la couche web (Nginx + "
    "Gunicorn + Django en MTV), la couche applicative découpée en neuf "
    "applications — un domaine métier chacune — et la couche données : "
    "PostgreSQL, les volumes, et les modèles ML scikit-learn sérialisés.")


# =============================================================================
# SLIDE 8 — DATA MODEL
# =============================================================================
diagram_slide(
    "4 · Architecture technique",
    "Modèle de données : entités et relations",
    "diag_datamodel.png",
    "User 1–1 Profile · User 1–0..1 TechnicianProfile · Catégorie 1–N Ticket · Ticket 1–N Commentaires / Pièces jointes / Historique.",
    "Le modèle de données est centré sur l'entité Ticket. Un utilisateur possède "
    "un profil, et optionnellement un profil technicien. La catégorie classe les "
    "tickets et porte à la fois les mots-clés de l'IA et le service par défaut. "
    "Chaque ticket trace ses commentaires, pièces jointes et son historique d'audit.")


# =============================================================================
# SLIDE 9 — TICKET LIFECYCLE
# =============================================================================
diagram_slide(
    "4 · Architecture technique",
    "Le cycle de vie d'un ticket, de A à Z",
    "diag_lifecycle.png",
    "Huit statuts : Ouvert → En attente d'affectation → Affecté → En cours → Résolu → Fermé, plus En attente d'information et Annulé.",
    "Le cœur du produit : le cycle de vie. Du dépôt à la clôture, avec "
    "l'affectation automatique ou manuelle après l'ouverture, une boucle "
    "« en attente d'information », et la possibilité d'annuler. Le temps de "
    "résolution est mesuré à la clôture.",
    area=(Inches(0.7), Inches(2.2), Inches(11.93), Inches(3.9)))


# =============================================================================
# SLIDE 10 — FONCTIONNALITÉS UTILISATEUR (screenshots)
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "5 · Fonctionnalités utilisateur")
title(s, "Déclarer et suivre un incident, simplement")
accent_bar(s)
shots = [
    (IMG / "03-nouveau-ticket.png", "Déclaration · suggestion IA en direct"),
    (IMG / "02-dashboard-user.png", "Tableau de bord utilisateur · ses tickets & KPIs"),
]
x = Inches(0.7)
for pic, cap in shots:
    if pic.exists():
        nx, ny, nw, nh = fit(str(pic), int(x), int(Inches(2.1)),
                             int(Inches(5.95)), int(Inches(3.7)))
        rect(s, nx - Inches(0.1), ny - Inches(0.1), nw + Inches(0.2), nh + Inches(0.2),
             WHITE, line=CLOUD, line_w=1, radius=0.03, shadow=True)
        s.shapes.add_picture(str(pic), nx, ny, width=nw, height=nh)
    textbox(s, x, Inches(6.0), Inches(5.95), Inches(0.5),
            [{"text": cap, "size": 12.5, "color": SLATE, "italic": True,
              "align": PP_ALIGN.CENTER}])
    x += Inches(6.2)
footer(s)
notes(s, "Côté utilisateur, l'expérience est volontairement simple : un formulaire "
        "de déclaration où l'IA suggère catégorie et priorité en direct, et un "
        "tableau de bord personnel pour suivre ses tickets et ses indicateurs.")


# =============================================================================
# SLIDE 11 — INTELLIGENCE ARTIFICIELLE
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "6 · Intelligence artificielle")
title(s, "Une IA qui classe, priorise et estime — dès la saisie")
accent_bar(s)

textbox(s, Inches(0.7), Inches(1.95), Inches(6), Inches(0.4),
        [{"text": "Un moteur en 3 couches (scikit-learn)", "size": 16,
          "color": INK, "bold": True}])
layers = [
    ("1 · Baseline mots-clés", "zéro donnée requise — toujours disponible", SLATE),
    ("2 · TF-IDF + Régression logistique", "catégorie + priorité depuis le texte", INDIGO),
    ("3 · Random Forest (dataset 1 200)", "estimation du délai de résolution", AMBER),
]
y = Inches(2.5)
for nm, sub, col in layers:
    rect(s, Inches(0.7), y, Inches(5.7), Inches(0.9), WHITE, line=CLOUD,
         line_w=1, radius=0.10, shadow=True)
    rect(s, Inches(0.7), y, Pt(6), Inches(0.9), col, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, Inches(0.95), y + Inches(0.1), Inches(5.3), Inches(0.72),
            [{"text": nm, "size": 14.5, "color": INK, "bold": True, "space_after": 1},
             {"text": sub, "size": 12, "color": SLATE}])
    y += Inches(1.04)

textbox(s, Inches(0.7), Inches(5.9), Inches(6), Inches(1.1),
        [{"text": [("Dégradation gracieuse : ", {"size": 12.5, "color": EMERALD, "bold": True}),
                   ("sans modèle entraîné, le moteur bascule sur les mots-clés.",
                    {"size": 12.5, "color": SLATE})], "space_after": 5},
         {"text": [("Pipeline : ", {"size": 12.5, "color": INDIGO, "bold": True}),
                   ("titre + description → catégorie / priorité → service + délai → affectation.",
                    {"size": 12.5, "color": SLATE})]}])

pic = IMG / "04-ticket-detail.png"
if pic.exists():
    nx, ny, nw, nh = fit(str(pic), int(Inches(6.85)), int(Inches(2.0)),
                         int(Inches(5.8)), int(Inches(4.0)))
    rect(s, nx - Inches(0.1), ny - Inches(0.1), nw + Inches(0.2), nh + Inches(0.2),
         WHITE, line=CLOUD, line_w=1, radius=0.03, shadow=True)
    s.shapes.add_picture(str(pic), nx, ny, width=nw, height=nh)
textbox(s, Inches(6.85), Inches(6.05), Inches(5.8), Inches(0.5),
        [{"text": "Analyse IA affichée sur le détail du ticket.",
          "size": 11.5, "color": SLATE, "italic": True, "align": PP_ALIGN.CENTER}])
footer(s)
notes(s, "L'IA est notre fonctionnalité différenciante. Trois couches : une "
        "baseline mots-clés sans données, des modèles texte TF-IDF + régression "
        "logistique pour catégorie et priorité, et un Random Forest sur 1200 "
        "incidents pour le délai. Si aucun modèle n'est entraîné, on retombe "
        "proprement sur les mots-clés.")


# =============================================================================
# SLIDE 12 — AFFECTATION AUTOMATIQUE
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "6 · Intelligence artificielle")
title(s, "Affectation automatique, simple et explicable")
accent_bar(s)

funnel = [
    ("Disponibles & non saturés", "on écarte les techniciens hors capacité", SLATE_L, SLATE),
    ("Spécialisés dans la catégorie", "réseau → Network Team, sécurité → Security Team…", INDIGO_L, INDIGO),
    ("Le moins chargé l'emporte", "équilibrage par ratio de charge", RGBColor(0xEC, 0xFD, 0xF5), EMERALD),
]
y = Inches(2.3)
for i, (h, d, fill, col) in enumerate(funnel):
    w = Inches(9.0 - i * 1.4)
    x = Inches(0.7)
    rect(s, x, y, w, Inches(1.05), fill, radius=0.10, shadow=True)
    rect(s, x, y, Pt(6), Inches(1.05), col, shape=MSO_SHAPE.RECTANGLE)
    badge = rect(s, x + Inches(0.25), y + Inches(0.27), Inches(0.5), Inches(0.5), col, radius=0.5)
    shape_text(badge, [{"text": str(i + 1), "size": 16, "color": WHITE, "bold": True}])
    textbox(s, x + Inches(1.0), y + Inches(0.16), w - Inches(1.2), Inches(0.8),
            [{"text": h, "size": 16, "color": INK, "bold": True, "space_after": 1},
             {"text": d, "size": 12.5, "color": SLATE}])
    if i < 2:
        arrow(s, x + Inches(0.4), y + Inches(1.05), x + Inches(0.4), y + Inches(1.25), col, 2)
    y += Inches(1.25)

co = rect(s, Inches(10.0), Inches(2.3), Inches(2.63), Inches(3.55), INK, radius=0.08, shadow=True)
textbox(s, Inches(10.2), Inches(2.5), Inches(2.3), Inches(3.2),
        [{"text": "auto_assign()", "size": 15, "color": LILAC,
          "bold": True, "font": "Consolas", "space_after": 8},
         {"text": "Capacity-aware", "size": 13, "color": WHITE, "bold": True, "space_after": 3},
         {"text": "Aucune boîte noire : chaque décision est traçable.",
          "size": 12, "color": CLOUD, "space_after": 8},
         {"text": "Source de vérité unique : la catégorie porte mots-clés ET service.",
          "size": 12, "color": CLOUD}])
footer(s)
notes(s, "L'affectation est volontairement simple et explicable. Trois filtres : "
        "disponibilité et capacité, puis spécialité de catégorie, puis le moins "
        "chargé. La catégorie est l'unique source de vérité : elle porte à la fois "
        "les mots-clés de l'IA et le service d'affectation.")


# =============================================================================
# SLIDE 13 — TABLEAU DE BORD ADMINISTRATEUR
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "7 · Administration & sécurité")
title(s, "Tableau de bord administrateur — piloter en un coup d'œil")
accent_bar(s)
pic = IMG / "06-dashboard-admin.png"
if pic.exists():
    nx, ny, nw, nh = fit(str(pic), int(Inches(0.7)), int(Inches(2.0)),
                         int(Inches(8.6)), int(Inches(4.9)))
    rect(s, nx - Inches(0.1), ny - Inches(0.1), nw + Inches(0.2), nh + Inches(0.2),
         WHITE, line=CLOUD, line_w=1, radius=0.03, shadow=True)
    s.shapes.add_picture(str(pic), nx, ny, width=nw, height=nh)
kpis = [("KPIs en direct", "volumes, ouverts, critiques", INDIGO),
        ("Graphiques Chart.js", "tendance & répartition", SKY),
        ("Gestion catégories", "mots-clés & service", AMBER),
        ("Suivi techniciens", "charge & spécialités", EMERALD)]
y = Inches(2.0)
for h, d, col in kpis:
    rect(s, Inches(9.6), y, Inches(3.05), Inches(1.12), WHITE, line=CLOUD,
         line_w=1, radius=0.10, shadow=True)
    rect(s, Inches(9.6), y, Pt(6), Inches(1.12), col, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, Inches(9.85), y + Inches(0.14), Inches(2.7), Inches(0.9),
            [{"text": h, "size": 14, "color": INK, "bold": True, "space_after": 2},
             {"text": d, "size": 11.5, "color": SLATE}])
    y += Inches(1.26)
footer(s)
notes(s, "L'administrateur pilote tout depuis un tableau de bord : volumes, "
        "incidents critiques, temps moyen de résolution, des graphiques Chart.js, "
        "et la gestion des catégories et des techniciens.")


# =============================================================================
# SLIDE 14 — SÉCURITÉ
# =============================================================================
s = slide(); bg(s, INK)
textbox(s, Inches(0.7), Inches(0.55), Inches(8), Inches(0.4),
        [{"text": "7 · ADMINISTRATION & SÉCURITÉ", "size": 13, "color": LILAC, "bold": True}])
textbox(s, Inches(0.7), Inches(0.95), Inches(12), Inches(1),
        [{"text": "La sécurité par construction, pas en option",
          "size": 31, "color": WHITE, "bold": True}])
rect(s, Inches(0.7), Inches(1.8), Inches(1.1), Pt(4), LILAC, shape=MSO_SHAPE.RECTANGLE)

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
    rect(s, cx, cyy, cw, ch, RGBColor(0x1E, 0x29, 0x3B), radius=0.10)
    textbox(s, cx + Inches(0.25), cyy + Inches(0.15), Inches(0.6), Inches(0.6),
            [{"text": "✓", "size": 22, "color": EMERALD, "bold": True}])
    textbox(s, cx + Inches(0.8), cyy + Inches(0.16), cw - Inches(1.0), ch - Inches(0.25),
            [{"text": h, "size": 14.5, "color": WHITE, "bold": True, "space_after": 2},
             {"text": d, "size": 11.5, "color": CLOUD}])
textbox(s, Inches(0.7), Inches(6.7), Inches(12), Inches(0.4),
        [{"text": "Interdits absolus : mots de passe en clair · publication du .env sur GitHub",
          "size": 13, "color": RGBColor(0xFB, 0xBF, 0x24), "bold": True}])
N[0] += 1; page_num(s, N[0])
notes(s, "La sécurité est traitée par construction. Le point fort : le contrôle "
        "d'accès au niveau de la ligne avec for_user, qui rend impossible de voir "
        "les tickets d'un autre. Ajoutez CSRF, uploads contrôlés, secrets en .env "
        "et un durcissement complet en production.")


# =============================================================================
# SLIDE 15 — DÉPLOIEMENT SUR AWS EC2 (NEW)
# =============================================================================
diagram_slide(
    "8 · Déploiement — AWS EC2 & Nginx",
    "Conteneurisé sur une instance EC2, servi par Nginx",
    "diag_deploy_ec2.png",
    "Security Group ports 22 & 80 · Nginx :80 sert /static & /media et proxy vers Gunicorn :8000 · PostgreSQL & volumes persistants · image tirée depuis GHCR.",
    "Pour le déploiement : une instance EC2 Ubuntu, avec un Security Group qui "
    "n'ouvre que les ports 22 (SSH) et 80 (HTTP). Sur la machine, Docker Compose "
    "orchestre trois conteneurs. Nginx écoute sur le port 80 : il sert "
    "directement les fichiers statiques et médias, et fait office de reverse "
    "proxy vers Gunicorn qui exécute Django sur le port 8000. PostgreSQL persiste "
    "les données dans un volume. L'image applicative est tirée depuis GitHub "
    "Container Registry avec docker compose pull.",
    area=(Inches(0.7), Inches(2.05), Inches(8.4), Inches(4.35)))
# right-side notes column on the EC2 slide
_s = prs.slides[len(prs.slides._sldIdLst) - 1]
rect(_s, Inches(9.35), Inches(2.05), Inches(3.28), Inches(4.35), SLATE_L, radius=0.08)
textbox(_s, Inches(9.6), Inches(2.25), Inches(2.85), Inches(4.0),
        [{"text": "Rôle de Nginx", "size": 15, "color": INK, "bold": True, "space_after": 7},
         {"text": "Termine le HTTP sur :80", "size": 12.5, "color": SLATE,
          "bullet": True, "bullet_color": EMERALD, "space_after": 7},
         {"text": "Sert /static & /media (cache, expires)", "size": 12.5, "color": SLATE,
          "bullet": True, "bullet_color": EMERALD, "space_after": 7},
         {"text": "Proxy → Gunicorn, en-têtes X-Forwarded-*", "size": 12.5, "color": SLATE,
          "bullet": True, "bullet_color": EMERALD, "space_after": 7},
         {"text": "client_max_body_size 10M", "size": 12.5, "color": SLATE,
          "bullet": True, "bullet_color": EMERALD, "space_after": 14},
         {"text": "Au démarrage (entrypoint)", "size": 15, "color": INK, "bold": True, "space_after": 7},
         {"text": "migrate + collectstatic", "size": 12.5, "color": SLATE,
          "bullet": True, "bullet_color": INDIGO, "space_after": 7},
         {"text": "(ré)entraînement de l'IA", "size": 12.5, "color": SLATE,
          "bullet": True, "bullet_color": INDIGO, "space_after": 7},
         {"text": "Gunicorn · 3 workers", "size": 12.5, "color": SLATE,
          "bullet": True, "bullet_color": INDIGO}])


# =============================================================================
# SLIDE 16 — CI/CD GITHUB ACTIONS (NEW)
# =============================================================================
diagram_slide(
    "8 · Déploiement — Intégration continue",
    "Chaque push validé, construit, scanné et publié — GitHub Actions",
    "diag_cicd.png",
    "Workflow ci-cd.yml : job test (lint, migrations, tests, check --deploy sur PostgreSQL) puis build-and-push (image Docker → GHCR + scan Trivy) sur main.",
    "Côté intégration continue, le workflow ci-cd.yml se déclenche à chaque push "
    "et chaque pull request sur main. Le premier job, test, tourne sur un vrai "
    "PostgreSQL : lint ruff, vérification des migrations, migrate, collectstatic, "
    "tests Django et check de déploiement. Si tout passe ET qu'on est sur main, "
    "le job build-and-push construit l'image Docker, la pousse sur GHCR taguée "
    "latest et par SHA, puis la scanne avec Trivy. Le déploiement sur EC2 se fait "
    "ensuite par docker compose pull + up.",
    area=(Inches(0.7), Inches(2.05), Inches(8.4), Inches(4.35)))
_s = prs.slides[len(prs.slides._sldIdLst) - 1]
rect(_s, Inches(9.35), Inches(2.05), Inches(3.28), Inches(4.35), SLATE_L, radius=0.08)
textbox(_s, Inches(9.6), Inches(2.25), Inches(2.85), Inches(4.0),
        [{"text": "Ce que la CI garantit", "size": 15, "color": INK, "bold": True, "space_after": 9},
         {"text": "Aucune régression ne part en prod", "size": 13, "color": SLATE,
          "bullet": True, "space_after": 9},
         {"text": "Migrations toujours cohérentes", "size": 13, "color": SLATE,
          "bullet": True, "space_after": 9},
         {"text": "Tests exécutés sur PostgreSQL réel", "size": 13, "color": SLATE,
          "bullet": True, "space_after": 9},
         {"text": "Image versionnée & publiée (GHCR)", "size": 13, "color": SLATE,
          "bullet": True, "space_after": 9},
         {"text": "Vulnérabilités remontées (Trivy)", "size": 13, "color": SLATE,
          "bullet": True}])


# =============================================================================
# SLIDE 17 — DIFFICULTÉS & SOLUTIONS
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "9 · Difficultés & solutions")
title(s, "Les problèmes techniques, traités par des choix robustes")
accent_bar(s)
challenges = [
    ("Démarrage à froid de l'IA", "baseline mots-clés + bascule automatique tant qu'aucun modèle n'est entraîné"),
    ("Cohérence IA / affectation", "la catégorie comme source unique : mots-clés ET service par défaut"),
    ("Sécurité multi-rôles", "filtrage au niveau du queryset (for_user) plutôt que dans les vues"),
    ("Dev SQLite vs prod PostgreSQL", "configuration entièrement pilotée par variables d'environnement"),
    ("Statiques & médias en conteneur", "volumes partagés Nginx ⇄ web, collectstatic au démarrage"),
    ("Reproductibilité du déploiement", "image unique buildée en CI, tirée à l'identique sur EC2"),
]
x0, y0 = Inches(0.7), Inches(2.15)
cw, ch, gx, gy = Inches(5.95), Inches(1.3), Inches(0.22), Inches(0.2)
for i, (h, d) in enumerate(challenges):
    cx = x0 + (cw + gx) * (i % 2)
    cy = y0 + (ch + gy) * (i // 2)
    rect(s, cx, cy, cw, ch, SLATE_L, radius=0.08, shadow=True)
    textbox(s, cx + Inches(0.28), cy + Inches(0.16), cw - Inches(0.5), ch - Inches(0.25),
            [{"text": [("✓  ", {"size": 14, "color": EMERALD, "bold": True}),
                       (h, {"size": 15, "color": INK, "bold": True})], "space_after": 3},
             {"text": d, "size": 12, "color": SLATE}])
footer(s)
notes(s, "Six difficultés concrètes et comment on les a résolues : le démarrage à "
        "froid de l'IA, la cohérence IA/affectation, la sécurité multi-rôles, la "
        "différence SQLite/PostgreSQL, les statiques en conteneur et la "
        "reproductibilité du déploiement grâce à une image unique buildée en CI.")


# =============================================================================
# SLIDE 18 — BILAN & PERSPECTIVES
# =============================================================================
s = slide(); bg(s, WHITE)
kicker(s, "10 · Bilan & perspectives")
title(s, "Une solution complète, sécurisée et déployée")
accent_bar(s)

left = rect(s, Inches(0.7), Inches(2.1), Inches(5.85), Inches(4.4), SLATE_L, radius=0.06)
textbox(s, Inches(1.0), Inches(2.3), Inches(5.3), Inches(0.5),
        [{"text": "Ce qui est livré", "size": 18, "color": INK, "bold": True}])
done = [
    ("Plateforme complète", "déclaration, cycle de vie, affectation, audit"),
    ("IA intégrée", "classification, priorité, délai estimé"),
    ("Administration & reporting", "dashboards par rôle, CSV / PDF"),
    ("Production", "Docker, CI/CD GitHub Actions, EC2 + Nginx"),
]
y = Inches(2.9)
for h, d in done:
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
    "HTTPS (Let's Encrypt) & nom de domaine sur EC2",
    "Déploiement continu automatique vers l'instance",
]
textbox(s, Inches(7.08), Inches(2.95), Inches(5.3), Inches(3.4),
        [{"text": f, "size": 14, "color": INK, "bullet": True, "space_after": 11}
         for f in future])
footer(s)
notes(s, "En bilan, nous livrons une plateforme complète : produit, IA, "
        "administration, et surtout une mise en production réelle avec CI/CD et "
        "EC2. Les perspectives : chatbot, base de connaissances active, détection "
        "de récurrences, HTTPS et déploiement continu automatique.")


# =============================================================================
# SLIDE 19 — CLOSING
# =============================================================================
s = slide(); bg(s, INK)
chip = rect(s, Inches(5.7), Inches(1.6), Inches(1.9), Inches(1.9), INDIGO, radius=0.22)
shape_text(chip, [{"text": "Io", "size": 60, "color": WHITE, "bold": True}])
textbox(s, Inches(0.7), Inches(3.7), Inches(12), Inches(1),
        [{"text": "Merci de votre attention", "size": 40, "color": WHITE, "bold": True,
          "align": PP_ALIGN.CENTER}])
textbox(s, Inches(0.7), Inches(4.7), Inches(12), Inches(0.6),
        [{"text": "Questions & démonstration", "size": 20,
          "color": LILAC, "align": PP_ALIGN.CENTER}])
textbox(s, Inches(0.7), Inches(5.9), Inches(12), Inches(0.7),
        [{"text": "Anas AIT ALI   &   Maryem EL MANSOURI", "size": 16, "color": WHITE,
          "align": PP_ALIGN.CENTER, "bold": True},
         {"text": "Encadré par Prof. Bousselham · Développement Web avec Django · 2025/2026",
          "size": 13, "color": CLOUD, "align": PP_ALIGN.CENTER}])
notes(s, "Merci de votre attention. Nous sommes prêts pour vos questions et pour "
        "une démonstration live de la plateforme.")


out = Path(__file__).resolve().parent / "IncidentOps_Campus_presentation.pptx"
prs.save(str(out))
print("Saved:", out, "-", len(prs.slides._sldIdLst), "slides")
