# -*- coding: utf-8 -*-
"""Render the IncidentOps Campus diagrams as standalone PNGs.

Each diagram is laid out on a 0..100 coordinate grid and saved to
``presentation/diagrams/``. They are checked visually on their own *before*
being embedded into the slide deck (build_deck.py), so the deck only ever
places already-verified images.

Diagrams produced:
  diag_usecase.png      -- UML use-case (4 actors + inheritance)
  diag_architecture.png -- layered MTV architecture + 9 Django apps
  diag_datamodel.png    -- entity / relationship model
  diag_deploy_ec2.png   -- AWS EC2 deployment topology (Docker Compose)
  diag_cicd.png         -- GitHub Actions CI/CD pipeline
  diag_lifecycle.png    -- ticket life-cycle state machine
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Circle, FancyArrowPatch
from matplotlib.lines import Line2D

OUT = Path(__file__).resolve().parent / "diagrams"
OUT.mkdir(exist_ok=True)

# ---- palette (matches the deck) ---------------------------------------------
INK      = "#0F172A"
INDIGO   = "#4F46E5"
INDIGO_L = "#EEF2FF"
SLATE    = "#475569"
SLATE_L  = "#F1F5F9"
WHITE    = "#FFFFFF"
EMERALD  = "#059669"
EMERALD_L= "#ECFDF5"
AMBER    = "#D97706"
AMBER_L  = "#FEF3C7"
ROSE     = "#E11D48"
ROSE_L   = "#FFE4E6"
SKY      = "#0284C7"
SKY_L    = "#EFF6FF"
CLOUD    = "#CBD5E1"

plt.rcParams["font.family"] = "DejaVu Sans"


# ---- helpers ----------------------------------------------------------------
def new_ax(w=12.0, h=6.75):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * h / w)
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    return fig, ax


def box(ax, x, y, w, h, lines, fc=WHITE, ec=SLATE, tc=INK, lw=1.6,
        rounding=1.6, align="center", pad=0.0):
    """Rounded box centred at (x, y). ``lines`` = list of (text, size, color, bold)."""
    p = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                       boxstyle=f"round,pad={pad},rounding_size={rounding}",
                       linewidth=lw, edgecolor=ec, facecolor=fc, zorder=3)
    ax.add_patch(p)
    _text_block(ax, x, y, w, h, lines, align)
    return (x, y, w, h)


def rectbox(ax, x, y, w, h, lines, fc=WHITE, ec=SLATE, lw=1.6, align="center",
            ls="-", zorder=3):
    p = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                       boxstyle="square,pad=0", linewidth=lw,
                       edgecolor=ec, facecolor=fc, zorder=zorder, linestyle=ls)
    ax.add_patch(p)
    _text_block(ax, x, y, w, h, lines, align)
    return (x, y, w, h)


def _text_block(ax, x, y, w, h, lines, align="center"):
    if not lines:
        return
    sizes = [ln[1] for ln in lines]
    total = sum(s * 1.5 for s in sizes)
    cur = y + total / 2 / 4.4  # tuned line spacing in data units
    ha = {"center": "center", "left": "left"}[align]
    tx = x if align == "center" else x - w / 2 + 1.4
    step = total / max(len(lines), 1) / 4.4
    cur = y + (len(lines) - 1) * step / 2
    for txt, size, color, bold in lines:
        ax.text(tx, cur, txt, ha=ha, va="center", fontsize=size,
                color=color, fontweight="bold" if bold else "normal", zorder=4)
        cur -= step


def L(text, size=11, color=INK, bold=True):
    return (text, size, color, bold)


def arrow(ax, p1, p2, color=SLATE, lw=1.8, style="-|>", ls="-", mut=14):
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=mut,
                        color=color, lw=lw, linestyle=ls,
                        shrinkA=2, shrinkB=2, zorder=2)
    ax.add_patch(a)


def line(ax, p1, p2, color=SLATE, lw=1.4, ls="-"):
    ax.add_line(Line2D([p1[0], p2[0]], [p1[1], p2[1]], color=color, lw=lw,
                       linestyle=ls, zorder=2))


def actor(ax, x, y, name, color=INK):
    """Stick-figure UML actor with a caption."""
    r = 1.5
    ax.add_patch(Circle((x, y + 5), r, fill=False, ec=color, lw=2, zorder=4))
    line(ax, (x, y + 5 - r), (x, y - 1), color, 2)        # torso
    line(ax, (x - 2.6, y + 2.4), (x + 2.6, y + 2.4), color, 2)  # arms
    line(ax, (x, y - 1), (x - 2.2, y - 5), color, 2)      # left leg
    line(ax, (x, y - 1), (x + 2.2, y - 5), color, 2)      # right leg
    ax.text(x, y - 7.4, name, ha="center", va="center", fontsize=11,
            fontweight="bold", color=color, zorder=4)


def save(fig, name):
    path = OUT / name
    fig.savefig(path, dpi=200, facecolor=WHITE, bbox_inches="tight",
                pad_inches=0.15)
    plt.close(fig)
    print("saved", path)


# =============================================================================
# 1) USE-CASE DIAGRAM
# =============================================================================
def usecase():
    fig, ax = new_ax(11, 7.9)
    H = ax.get_ylim()[1]            # ~71.8

    # system boundary
    rectbox(ax, 65, H / 2, 66, H - 3, [], fc="#FCFCFE", ec=INK, lw=1.8)
    ax.text(34, H - 2.6, "IncidentOps Campus", ha="left", va="top",
            fontsize=12, color=INK, fontweight="bold")

    acolor = {"Visiteur": SLATE, "Utilisateur": SKY,
              "Technicien": INDIGO, "Administrateur": EMERALD}
    ay = {"Visiteur": 60, "Utilisateur": 44, "Technicien": 28,
          "Administrateur": 12}
    for nm, y in ay.items():
        actor(ax, 9, y, nm, acolor[nm])

    # generalization tree on the far left (children inherit upward)
    line(ax, (4, ay["Administrateur"]), (4, ay["Visiteur"]), CLOUD, 1.8)
    arrow(ax, (4, ay["Utilisateur"]), (4, ay["Visiteur"] - 0.2), CLOUD, 1.8,
          style="-|>", mut=20)
    for nm in ay:
        line(ax, (4, ay[nm]), (6.8, ay[nm]), CLOUD, 1.4)
    ax.text(1.8, (ay["Visiteur"] + ay["Administrateur"]) / 2, "héritage",
            fontsize=8, color=SLATE, style="italic", rotation=90,
            va="center", ha="center")

    # use cases (ellipses), single column, grouped by actor band
    def uc(x, y, label, color):
        e = Ellipse((x, y), 32, 5.4, facecolor=WHITE, edgecolor=color, lw=1.6,
                    zorder=3)
        ax.add_patch(e)
        ax.text(x, y, label, ha="center", va="center", fontsize=8.6,
                color=INK, zorder=4)
        return (x, y)

    cx = 63
    bands = {
        "Visiteur": [("Consulter l'accueil", 62),
                     ("S'inscrire / se connecter", 55.8)],
        "Utilisateur": [("Déclarer un incident", 49.6),
                        ("Suivre & commenter ses tickets", 43.3),
                        ("Joindre une pièce jointe", 37.1)],
        "Technicien": [("Traiter les tickets affectés", 30.9),
                       ("Changer le statut / résoudre", 24.7)],
        "Administrateur": [("Gérer comptes & catégories", 18.4),
                           ("Affecter les tickets (auto / manuel)", 12.2),
                           ("Tableaux de bord & rapports", 6)],
    }
    pts = {}
    for nm, items in bands.items():
        for label, y in items:
            pts.setdefault(nm, []).append(uc(cx, y, label, acolor[nm]))
    for nm, plist in pts.items():
        for (px, py) in plist:
            line(ax, (12, ay[nm]), (px - 16, py), acolor[nm], 1.2)

    # <<include>> Classification IA from "Déclarer un incident"
    decl = pts["Utilisateur"][0]
    iax, iay = 86, 49.6
    e = Ellipse((iax, iay), 22, 5.4, facecolor=AMBER_L, edgecolor=AMBER,
                lw=1.6, zorder=3)
    ax.add_patch(e)
    ax.text(iax, iay, "Classifier (IA)", ha="center", va="center",
            fontsize=8.6, color=INK, zorder=4)
    arrow(ax, (decl[0] + 16, iay), (iax - 11, iay), color=AMBER, lw=1.3,
          style="-|>", ls=(0, (4, 3)))
    ax.text((decl[0] + 16 + iax - 11) / 2, iay + 2.6, "«include»",
            fontsize=7.5, color=AMBER, style="italic", ha="center")

    save(fig, "diag_usecase.png")


# =============================================================================
# 2) LAYERED ARCHITECTURE + 9 APPS
# =============================================================================
def architecture():
    fig, ax = new_ax(12, 6.9)
    H = ax.get_ylim()[1]

    def band(y, h, fc, ec, label):
        rectbox(ax, 50, y, 94, h, [], fc=fc, ec=ec, lw=1.4)
        ax.text(5.5, y, label, ha="left", va="center", fontsize=8.5,
                color=ec, fontweight="bold", rotation=90)

    # --- Presentation tier ---
    band(H - 6, 8, "#FCFCFE", CLOUD, "CLIENT")
    box(ax, 50, H - 6, 70, 5.2,
        [L("Navigateur  ·  Templates Django + Tailwind CSS + Alpine.js + Chart.js",
           10.5, INK, True)], fc=SLATE_L, ec=SLATE, rounding=1.0)

    # --- Web tier ---
    by = H - 15
    band(by, 8, SKY_L, SKY, "WEB")
    box(ax, 22, by, 24, 5.2, [L("Nginx", 11, INK, True),
                              L("reverse proxy · static/media", 8.5, SLATE, False)],
        fc=WHITE, ec=EMERALD, rounding=1.0)
    box(ax, 50, by, 24, 5.2, [L("Gunicorn (WSGI)", 11, INK, True),
                              L("3 workers", 8.5, SLATE, False)],
        fc=WHITE, ec=SKY, rounding=1.0)
    box(ax, 78, by, 24, 5.2, [L("Django 5 — MTV", 11, INK, True),
                              L("URLs · Views · Templates", 8.5, SLATE, False)],
        fc=INDIGO_L, ec=INDIGO, rounding=1.0)
    arrow(ax, (34, by), (38, by), SLATE, 1.6)
    arrow(ax, (62, by), (66, by), SLATE, 1.6)

    # --- Application tier : the 9 apps ---
    ay0 = H - 27
    band(ay0, 13, "#FCFCFE", INDIGO, "APPLICATIONS  DJANGO")
    apps = [
        ("accounts", "rôles · profils", INDIGO),
        ("categories", "mots-clés · service", SKY),
        ("tickets", "incidents · audit", INDIGO),
        ("technicians", "auto-affectation", INDIGO),
        ("ai_classifier", "moteur IA", AMBER),
        ("dashboard", "KPIs · graphiques", EMERALD),
        ("notifications", "in-app · email", SLATE),
        ("knowledge_base", "articles", SLATE),
        ("reports", "CSV · PDF", SLATE),
    ]
    cols = 5
    bw, bh = 16.5, 4.6
    x0 = 11
    gx = 18
    for i, (nm, sub, col) in enumerate(apps):
        r, c = divmod(i, cols)
        x = x0 + c * gx
        y = ay0 + 3.6 - r * 5.6
        box(ax, x, y, bw, bh, [L(nm, 9.3, INK, True), L(sub, 7.6, SLATE, False)],
            fc=WHITE, ec=col, rounding=0.9, lw=1.5)

    # --- Data tier ---
    dy = 7
    band(dy, 8.5, SKY_L, SKY, "DONNÉES")
    box(ax, 22, dy, 26, 5.4, [L("PostgreSQL 16", 11, INK, True),
                              L("(SQLite en local)", 8.2, SLATE, False)],
        fc=WHITE, ec=SKY, rounding=1.0)
    box(ax, 50, dy, 26, 5.4, [L("Volumes", 11, INK, True),
                              L("media · static", 8.2, SLATE, False)],
        fc=WHITE, ec=SLATE, rounding=1.0)
    box(ax, 78, dy, 26, 5.4, [L("Modèles ML (.joblib)", 10.5, INK, True),
                              L("scikit-learn", 8.2, SLATE, False)],
        fc=AMBER_L, ec=AMBER, rounding=1.0)

    # tier connectors
    arrow(ax, (50, H - 8.6), (50, by + 2.6), SLATE, 1.8)
    arrow(ax, (50, by - 2.6), (50, ay0 + 6.5), SLATE, 1.8)
    arrow(ax, (50, ay0 - 6.5), (50, dy + 2.7), SLATE, 1.8)

    save(fig, "diag_architecture.png")


# =============================================================================
# 3) DATA MODEL (ERD)
# =============================================================================
def datamodel():
    fig, ax = new_ax(12, 6.6)
    H = ax.get_ylim()[1]

    def entity(x, y, title, fields, color):
        w, hd = 22, 4.2
        rows = len(fields)
        h = hd + rows * 3.0
        top = y + h / 2
        rectbox(ax, x, y, w, h, [], fc=WHITE, ec=color, lw=1.8)
        rectbox(ax, x, top - hd / 2, w, hd, [L(title, 10.5, WHITE, True)],
                fc=color, ec=color, lw=1.8)
        for i, f in enumerate(fields):
            ax.text(x - w / 2 + 1.6, top - hd - 1.6 - i * 3.0, f, ha="left",
                    va="center", fontsize=8.0, color=INK, zorder=4)
        return dict(x=x, y=y, w=w, h=h, top=top, bot=y - h / 2,
                    l=x - w / 2, r=x + w / 2)

    U = entity(18, H - 12, "User", ["• username", "• role", "• email"], INDIGO)
    P = entity(18, H - 30, "Profile", ["• phone", "• avatar"], SKY)
    T = entity(50, H - 17, "Ticket",
               ["• reference", "• status", "• priority", "• requester →",
                "• assignee →", "• AI fields"], INDIGO)
    C = entity(50, H - 42, "Category",
               ["• name", "• keywords", "• default service"], SKY)
    TP = entity(18, H - 47, "TechnicianProfile",
                ["• specialties", "• capacity"], EMERALD)
    CM = entity(82, H - 11, "Comment", ["• body", "• internal?"], SLATE)
    AT = entity(82, H - 26, "Attachment", ["• file", "• size"], SLATE)
    TH = entity(82, H - 41, "TicketHistory", ["• action", "• timestamp"], AMBER)

    def rel(a, b, label, card_a, card_b, side="h"):
        if side == "h":
            p1 = (a["r"], a["y"]); p2 = (b["l"], b["y"])
        else:
            p1 = (a["x"], a["bot"]); p2 = (b["x"], b["top"])
        line(ax, p1, p2, SLATE, 1.4)
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx, my + 1.6, label, ha="center", va="center", fontsize=7.5,
                color=INDIGO, style="italic", fontweight="bold")
        ax.text(p1[0] + (2.2 if side == "h" else 0),
                p1[1] - (0 if side == "h" else 2.0) + (1.5 if side == "h" else 0),
                card_a, fontsize=7.5, color=SLATE, ha="center")
        ax.text(p2[0] - (2.2 if side == "h" else 0),
                p2[1] + (0 if side == "h" else 2.0) + (1.5 if side == "h" else 0),
                card_b, fontsize=7.5, color=SLATE, ha="center")

    rel(U, P, "possède", "1", "1", side="v")
    rel(U, T, "déclare", "1", "N")

    # User -> TechnicianProfile (spécialise) routed on the far left so it
    # never crosses the Profile box that sits between them.
    lx = 4.5
    line(ax, (U["l"], U["y"] - 2.5), (lx, U["y"] - 2.5), SLATE, 1.4)
    line(ax, (lx, U["y"] - 2.5), (lx, TP["y"]), SLATE, 1.4)
    line(ax, (lx, TP["y"]), (TP["l"], TP["y"]), SLATE, 1.4)
    ax.text(lx - 1.4, (U["y"] - 2.5 + TP["y"]) / 2, "spécialise", rotation=90,
            fontsize=7.5, color=INDIGO, style="italic", fontweight="bold",
            ha="center", va="center")
    ax.text(TP["l"] + 2.2, TP["y"] + 1.6, "0..1", fontsize=7.5, color=SLATE,
            ha="center")
    rel(T, C, "classe", "N", "1", side="v")
    rel(T, CM, "reçoit", "1", "N")
    rel(T, AT, "porte", "1", "N")
    rel(T, TH, "trace", "1", "N")

    save(fig, "diag_datamodel.png")


# =============================================================================
# 4) DEPLOYMENT ON AWS EC2
# =============================================================================
def deploy_ec2():
    fig, ax = new_ax(12, 6.7)
    H = ax.get_ylim()[1]            # ~55.8

    # users / internet
    box(ax, 11, H - 13, 17, 9,
        [L("Utilisateurs", 11, INK, True), L("Navigateur", 8.5, SLATE, False),
         L("HTTP :80", 8.5, SLATE, False)], fc=SLATE_L, ec=SLATE, rounding=1.2)

    # AWS cloud boundary
    rectbox(ax, 58, H / 2 - 1, 80, H - 6, [], fc="#FCFCFE", ec=AMBER, lw=1.8)
    ax.text(21, H - 3.6, "AWS  Cloud", ha="left", va="center", fontsize=10,
            color=AMBER, fontweight="bold")

    # GHCR registry (top-right, clear of the EC2 label)
    box(ax, 78, H - 8, 32, 6.5,
        [L("ghcr.io/…/incidentops:latest", 8.4, INK, True),
         L("image tirée par docker compose pull", 7.4, SLATE, False)],
        fc=AMBER_L, ec=AMBER, rounding=1.0)

    # EC2 instance boundary
    rectbox(ax, 56, H / 2 - 3.5, 66, H - 17, [], fc=WHITE, ec=SKY, lw=1.6)
    ax.text(25, H - 12.5, "EC2  ·  Ubuntu  ·  Security Group [22, 80]",
            ha="left", va="center", fontsize=9, color=SKY, fontweight="bold")

    # Docker Compose boundary
    rectbox(ax, 59, H / 2 - 5.5, 60, H - 25, [], fc=INDIGO_L, ec=INDIGO, lw=1.6)
    ax.text(31, H - 19, "Docker Compose", ha="left", va="center", fontsize=9,
            color=INDIGO, fontweight="bold")

    cy = H / 2 - 7
    box(ax, 41, cy, 18, 10,
        [L("nginx", 11, INK, True), L(":80 · reverse proxy", 8.2, SLATE, False),
         L("sert static / media", 8.2, SLATE, False)],
        fc=EMERALD_L, ec=EMERALD, rounding=1.1)
    box(ax, 61, cy, 18, 10,
        [L("web", 11, INK, True), L("Gunicorn + Django", 8.2, SLATE, False),
         L(":8000 · 3 workers", 8.2, SLATE, False)],
        fc=WHITE, ec=INDIGO, rounding=1.1)
    box(ax, 81, cy, 16, 10,
        [L("db", 11, INK, True), L("PostgreSQL 16", 8.4, SKY, False)],
        fc=SKY_L, ec=SKY, rounding=1.1)

    # volumes under the containers
    vy = cy - 11
    for vx, lab, col in [(41, "static / media", SLATE), (81, "pgdata", SKY)]:
        box(ax, vx, vy, 17, 4.4, [L("volume · " + lab, 8, col, True)],
            fc=WHITE, ec=col, rounding=0.8, lw=1.3)
    arrow(ax, (41, cy - 5), (41, vy + 2.3), CLOUD, 1.4)
    arrow(ax, (81, cy - 5), (81, vy + 2.3), CLOUD, 1.4)

    # request path
    arrow(ax, (19.5, H - 14), (31.5, cy), SLATE, 2.2)
    ax.text(25, H * 0.42, "HTTP", fontsize=8, color=SLATE, ha="center",
            style="italic")
    arrow(ax, (50.5, cy), (51.5, cy), SLATE, 2.0)
    ax.text(51, cy + 2.0, "proxy", fontsize=7.5, color=SLATE, ha="center")
    arrow(ax, (70.5, cy), (72.5, cy), SLATE, 2.0)
    ax.text(71.5, cy + 2.0, "SQL", fontsize=7.5, color=SLATE, ha="center")

    # GHCR pulls the image into the web container
    arrow(ax, (78, H - 11.5), (61, cy + 5.2), AMBER, 1.6, ls=(0, (4, 3)))

    save(fig, "diag_deploy_ec2.png")


# =============================================================================
# 5) CI/CD PIPELINE (GitHub Actions)
# =============================================================================
def cicd():
    fig, ax = new_ax(12, 6.7)
    H = ax.get_ylim()[1]

    # developer + trigger
    box(ax, 9, H - 9, 15, 8,
        [L("Développeur", 10, INK, True), L("git push", 8.2, SLATE, False),
         L("main / PR", 8.2, SLATE, False)], fc=SLATE_L, ec=SLATE, rounding=1.1)
    box(ax, 9, H - 26, 15, 7,
        [L("GitHub", 10, INK, True), L("dépôt", 8.2, SLATE, False)],
        fc=INK, ec=INK, tc=WHITE, rounding=1.1)
    # recolor GitHub text white
    arrow(ax, (9, H - 13), (9, H - 22.5), SLATE, 1.8)

    # JOB 1 — test
    rectbox(ax, 52, H - 12, 78, 16, [], fc=SKY_L, ec=SKY, lw=1.6)
    ax.text(15.5, H - 5.6, "Job  test  ·  ubuntu-latest  ·  service: postgres:16",
            ha="left", va="center", fontsize=8.5, color=SKY, fontweight="bold")
    steps1 = ["checkout", "setup-python 3.11", "pip install + ruff",
              "ruff (lint)", "makemigrations\n--check", "migrate", "tests",
              "check --deploy"]
    sx0, sw, sgap = 17, 8.6, 1.4
    sy = H - 13
    prev = None
    for i, st in enumerate(steps1):
        x = sx0 + i * (sw + sgap)
        last = i == len(steps1) - 1
        col = EMERALD if last else SKY
        box(ax, x, sy, sw, 7.6, [L(l, 7.4, INK, True) for l in [st]] if "\n" not in st
            else [L(st.split("\n")[0], 7.4, INK, True), L(st.split("\n")[1], 7.4, INK, True)],
            fc=WHITE, ec=col, rounding=0.7, lw=1.4)
        if prev is not None:
            arrow(ax, (prev, sy), (x - sw / 2, sy), SLATE, 1.3, mut=10)
        prev = x + sw / 2

    # JOB 2 — build & push
    rectbox(ax, 52, H - 33, 78, 15, [], fc=EMERALD_L, ec=EMERALD, lw=1.6)
    ax.text(15.5, H - 27, "Job  build-and-push  ·  needs: test  ·  if push → main",
            ha="left", va="center", fontsize=8.5, color=EMERALD, fontweight="bold")
    steps2 = [("Build image\nDocker", INDIGO),
              ("Push GHCR\nlatest + sha", INDIGO),
              ("Trivy scan\nHIGH/CRITICAL", AMBER)]
    bx0, bw = 24, 15
    by = H - 34
    prev = None
    for i, (st, col) in enumerate(steps2):
        x = bx0 + i * (bw + 4)
        a, b = st.split("\n")
        box(ax, x, by, bw, 8, [L(a, 8.4, INK, True), L(b, 7.6, SLATE, False)],
            fc=WHITE, ec=col, rounding=0.8, lw=1.5)
        if prev is not None:
            arrow(ax, (prev, by), (x - bw / 2, by), SLATE, 1.4)
        prev = x + bw / 2

    # link test -> build (only if green & main)
    arrow(ax, (24, H - 16.8), (24, H - 30), EMERALD, 1.8)
    ax.text(25.5, H - 23.4, "tests OK\n& branche main", fontsize=7.5,
            color=EMERALD, va="center", style="italic")

    # deploy to EC2
    box(ax, 86, H - 34, 18, 8,
        [L("EC2", 10, INK, True), L("docker compose", 7.8, SLATE, False),
         L("pull + up -d", 7.8, SLATE, False)], fc=AMBER_L, ec=AMBER, rounding=1.0)
    arrow(ax, (71, by), (77, H - 34), AMBER, 1.8, ls=(0, (4, 3)))
    ax.text(74.5, H - 31, "deploy", fontsize=7.5, color=AMBER, ha="center",
            style="italic")

    save(fig, "diag_cicd.png")


# =============================================================================
# 6) TICKET LIFECYCLE
# =============================================================================
def lifecycle():
    fig, ax = new_ax(12, 5.0)
    H = ax.get_ylim()[1]

    states = [("Ouvert", SKY), ("En attente\nd'affectation", SLATE),
              ("Affecté", INDIGO), ("En cours", INDIGO),
              ("Résolu", EMERALD), ("Fermé", SLATE)]
    n = len(states)
    bw, bh = 12.5, 9
    gap = (100 - 6 - n * bw) / (n - 1)
    x0 = 3 + bw / 2
    y = H - 14
    xs = []
    for i, (nm, col) in enumerate(states):
        x = x0 + i * (bw + gap)
        xs.append(x)
        a = nm.split("\n")
        box(ax, x, y, bw, bh, [L(t, 9.2, INK, True) for t in a],
            fc=WHITE, ec=col, rounding=1.4, lw=2)
        if i > 0:
            arrow(ax, (xs[i - 1] + bw / 2, y), (x - bw / 2, y), SLATE, 1.8)

    ax.text(xs[1] + (xs[2] - xs[1]) / 2, y + 6.5, "affectation auto / manuelle",
            ha="center", fontsize=8, color=INDIGO, style="italic")

    # branch: En attente d'information (from En cours)
    by = y - 16
    box(ax, xs[3], by, bw + 2, 7, [L("En attente", 8.6, WHITE, True),
                                   L("d'information", 8.6, WHITE, True)],
        fc=AMBER, ec=AMBER, rounding=1.2)
    arrow(ax, (xs[3], y - bh / 2), (xs[3], by + 3.5), AMBER, 1.6)
    arrow(ax, (xs[3] + 2, by + 3.5), (xs[3] + 4, y - bh / 2), AMBER, 1.4,
          ls=(0, (3, 2)))

    # branch: Annulé (from Ouvert / En attente)
    box(ax, xs[0], by, bw, 7, [L("Annulé", 9.2, WHITE, True)],
        fc=ROSE, ec=ROSE, rounding=1.2)
    arrow(ax, (xs[0], y - bh / 2), (xs[0], by + 3.5), ROSE, 1.6)

    save(fig, "diag_lifecycle.png")


if __name__ == "__main__":
    usecase()
    architecture()
    datamodel()
    deploy_ec2()
    cicd()
    lifecycle()
    print("All diagrams written to", OUT)
