"""QC evening report renderer (FR). Usage: python3 qc_soir_render.py snapshot.json out.png
snapshot.json = the JSON from cell A1 of the sheet 'QC Soir snapshot' (written by the Apps Script snapshotQcSoir).
{date, at, qc, co, ns, s, old, unk, rows:[[wh,ns,s,qc,co]], people:[[name,qc,co]]}
"""
import sys, json, datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Rectangle

for f in fm.findSystemFonts():
    if "/inter/" in f.lower() and "Display" not in f:
        fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Inter"

S = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
d = datetime.date.fromisoformat(S["date"])
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
hh, mm = S["at"].split(":")
TXT = dict(
    title=f"Rapport QC du {d.day} {MOIS[d.month-1]} {d.year}",
    sub=f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month-1]} {d.year}  ·  Transactions logistiques Burundi  ·  QC et corrections du jour, documents ouverts selon la situation de {int(hh)} h {mm}",
    org="One Acre Fund Burundi", team="Équipe Données Logistique", datepill=f"{d.day} {MOIS[d.month-1].upper()} {d.year}",
    t1="QC réalisés aujourd'hui", t1s="documents contrôlés par l'équipe Données",
    t2="Corrections faites aujourd'hui", t2s="cases cochées « Corrected »",
    t3="Documents encore ouverts", t3s="{ns} non soumis  ·  {s} soumis, pas encore corrigés",
    t4="Ouverts depuis plus de 7 jours", t4s="{p} % des ouverts  ·  +{u} sans date de QC",
    wh="Par entrepôt", whs="Documents ouverts (2026) et travail de l'équipe Données aujourd'hui",
    c_wh="ENTREPÔT", c_open="DOCUMENTS OUVERTS", c_qc="QC AUJ.", c_co="CORRIGÉS AUJ.",
    lg_ns="Non soumis par l'entrepôt", lg_s="Soumis, pas encore corrigé",
    team_h="Équipe Données, aujourd'hui", team_s="Documents contrôlés et corrections cochées",
    other="Autres", total="TOTAL",
    sub_h="Soumission par entrepôt", sub_s="Part des documents ouverts déjà soumis par l'entrepôt", submitted="soumis",
    none="Aucune activité enregistrée aujourd'hui",
    foot1="Non soumis = QC en échec, l'entrepôt n'a pas encore envoyé le document corrigé. Soumis = envoyé, la case Corrected n'est pas encore cochée. Chiffres en documents, 2026 uniquement.",
    foot2="« Autres » = D-BURUND, MURAMVYA, Returns. « Ouverts depuis plus de 7 jours » : âge du document (non soumis) ou attente depuis la soumission ; les documents sans date de QC sont comptés à part.",
)

NAVY = "#0B1F3A"; INK = "#0F172A"; MUTED = "#64748B"; LINE = "#E2E8F0"; BG = "#F1F5F9"; CARD = "#FFFFFF"
BLUE = "#2563EB"; ORG = "#E8730C"; GRN = "#0E9F82"; RED = "#DC2626"; SOFT = "#F8FAFC"

rows = sorted(([w, a, b, q, c] for w, a, b, q, c in S["rows"]), key=lambda r: (-(r[1] + r[2]), r[0]))
NR = len(rows); NRV = max(NR, 15)
ns_tot, s_tot = S["ns"], S["s"]; open_tot = ns_tot + s_tot
n_qc, n_co = S["qc"], S["co"]
pct_old = round(S["old"] / open_tot * 100) if open_tot else 0
people = sorted(S["people"], key=lambda p: (-(p[1] + p[2]), p[0]))[:5]

W = 1600; rh = 44; HDR = 225
LEFT_Y = HDR + 145
H = LEFT_Y + 150 + NRV * rh + 70 + 120
fig = plt.figure(figsize=(W / 100, H / 100), dpi=100); fig.patch.set_facecolor(BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")

def T(x, y, s, size=14, color=INK, weight="regular", ha="left", va="center"):
    ax.text(x, y, s, fontsize=size * 0.75, color=color, fontweight=weight, ha=ha, va=va)
def rr(x, y, w, h, fc, r=12, ec="none", lw=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))
def card(x, y, w, h):
    rr(x + 0, y + 3, w, h, "#CBD5E1", r=16)
    rr(x, y, w, h, CARD, r=16, ec=LINE, lw=1)
M = 50

ax.add_patch(Rectangle((0, 0), W, HDR, fc=NAVY, ec="none"))
ax.add_patch(Rectangle((0, 0), 10, HDR, fc=BLUE, ec="none"))
T(M, 62, TXT["org"].upper(), 12.5, "#93C5FD", "bold")
T(M, 105, TXT["title"], 38, "white", "bold")
T(M, 150, TXT["sub"], 14, "#CBD5E1")
T(W - M, 62, TXT["team"].upper(), 12.5, "#93C5FD", "bold", "right")
rr(W - M - 210, 92, 210, 44, "#16305A", r=22); T(W - M - 105, 114, TXT["datepill"], 15, "white", "bold", "center")

kw = (W - 2 * M - 3 * 22) / 4; ky = HDR - 40; kh = 150
kp = [(str(n_qc), TXT["t1"], TXT["t1s"], NAVY), (str(n_co), TXT["t2"], TXT["t2s"], GRN),
      (str(open_tot), TXT["t3"], TXT["t3s"].format(ns=ns_tot, s=s_tot), ORG),
      (str(S["old"]), TXT["t4"], TXT["t4s"].format(p=pct_old, u=S["unk"]), RED)]
for i, (big, lab, sub, col) in enumerate(kp):
    x = M + i * (kw + 22); card(x, ky, kw, kh)
    ax.add_patch(FancyBboxPatch((x, ky + 22), 6, kh - 44, boxstyle="round,pad=0,rounding_size=3", fc=col, ec="none"))
    T(x + 30, ky + 34, lab.upper(), 11.5, MUTED, "bold")
    T(x + 30, ky + 82, big, 48, col, "bold")
    T(x + 30, ky + 128, sub, 11.5, MUTED)

cy = LEFT_Y; cw = 1060; ch = 150 + NRV * rh + 62
card(M, cy, cw, ch)
T(M + 28, cy + 38, TXT["wh"], 22, INK, "bold"); T(M + 28, cy + 66, TXT["whs"], 13, MUTED)
lx = M + cw - 28
ax.add_patch(FancyBboxPatch((lx - 470, cy + 31), 14, 14, boxstyle="round,pad=0,rounding_size=4", fc=ORG, ec="none"))
T(lx - 448, cy + 38, TXT["lg_ns"], 12.5, INK)
ax.add_patch(FancyBboxPatch((lx - 215, cy + 31), 14, 14, boxstyle="round,pad=0,rounding_size=4", fc=BLUE, ec="none"))
T(lx - 193, cy + 38, TXT["lg_s"], 12.5, INK)
hy = cy + 112
rr(M + 14, hy - 18, cw - 28, 36, SOFT, r=8)
cx = {"wh": M + 34, "bar": M + 190, "qc": M + cw - 215, "co": M + cw - 85}
T(cx["wh"], hy, TXT["c_wh"], 10.5, MUTED, "bold"); T(cx["bar"], hy, TXT["c_open"], 10.5, MUTED, "bold")
T(cx["qc"], hy, TXT["c_qc"], 10.5, NAVY, "bold", "center"); T(cx["co"], hy, TXT["c_co"], 10.5, GRN, "bold", "center")
bmax = max([a + b for _, a, b, _, _ in rows] + [1]); bw = 440; g = 2
for i, (wh, ns, s, q, c) in enumerate(rows):
    y = hy + 18 + rh / 2 + 4 + i * rh
    if i: ax.plot([M + 28, M + cw - 28], [y - rh / 2, y - rh / 2], color=LINE, lw=0.8)
    T(cx["wh"], y, wh, 15, INK, "bold")
    x0 = cx["bar"]
    rr(x0, y - 3, bw, 6, "#EEF2F7", r=3)
    if ns:
        w = max(ns / bmax * bw - g, 6); rr(x0, y - 9, w, 18, ORG, r=5); x0 += w + g
    if s:
        w = max(s / bmax * bw - g, 6); rr(x0, y - 9, w, 18, BLUE, r=5); x0 += w + g
    T(x0 + 10, y, f"{ns+s}", 14.5, INK, "bold")
    if ns and s: T(x0 + 10 + len(str(ns + s)) * 10.5 + 10, y, f"{ns} + {s}", 11.5, MUTED)
    if q: rr(cx["qc"] - 20, y - 13, 40, 26, NAVY, r=13); T(cx["qc"], y, str(q), 14, "white", "bold", "center")
    else: T(cx["qc"], y, "·", 16, "#CBD5E1", "regular", "center")
    if c: rr(cx["co"] - 20, y - 13, 40, 26, GRN, r=13); T(cx["co"], y, str(c), 14, "white", "bold", "center")
    else: T(cx["co"], y, "·", 16, "#CBD5E1", "regular", "center")
yb = hy + 18 + 4 + NRV * rh
rr(M + 14, yb + 4, cw - 28, 42, SOFT, r=8)
T(cx["wh"], yb + 25, TXT["total"], 13, INK, "bold")
T(cx["bar"], yb + 25, f"{open_tot}", 15, INK, "bold"); T(cx["bar"] + 48, yb + 25, f"{ns_tot} + {s_tot}", 12, MUTED)
T(cx["qc"], yb + 25, str(n_qc), 15, NAVY, "bold", "center"); T(cx["co"], yb + 25, str(n_co), 15, GRN, "bold", "center")

rx = M + cw + 22; rw = W - M - rx
th = 330; card(rx, cy, rw, th)
T(rx + 26, cy + 38, TXT["team_h"], 20, INK, "bold"); T(rx + 26, cy + 64, TXT["team_s"], 12.5, MUTED)
if people:
    qmax = max([p[1] for p in people] + [p[2] for p in people] + [1])
    for i, (p, pq, pc) in enumerate(people[:3]):
        y = cy + 112 + i * 72
        ini = "".join(w[0] for w in p.split()[:2]).upper()
        ax.add_patch(plt.Circle((rx + 50, y + 16), 22, fc="#E0E7FF", ec="none")); T(rx + 50, y + 16, ini, 13, BLUE, "bold", "center")
        T(rx + 86, y + 2, p, 14.5, INK, "bold")
        bx = rx + 86; bl = rw - 86 - 90
        rr(bx, y + 16, bl, 8, "#EEF2F7", r=4)
        if pq: rr(bx, y + 16, max(pq / qmax * bl, 8), 8, NAVY, r=4)
        T(rx + rw - 26, y + 20, f"{pq} QC", 13, NAVY, "bold", "right")
        rr(bx, y + 34, bl, 8, "#EEF2F7", r=4)
        if pc: rr(bx, y + 34, max(pc / qmax * bl, 8), 8, GRN, r=4)
        T(rx + rw - 26, y + 38, f"{pc} corr.", 13, GRN if pc else MUTED, "bold", "right")
else:
    T(rx + 26, cy + 170, TXT["none"], 13, MUTED)

dy = cy + th + 22; dh = ch - th - 22
card(rx, dy, rw, dh)
T(rx + 26, dy + 38, TXT["sub_h"], 20, INK, "bold"); T(rx + 26, dy + 64, TXT["sub_s"], 12, MUTED)
srows = [(w, a, b) for w, a, b, _, _ in rows if a + b > 0]
srows.sort(key=lambda r: (r[0] == "Autres", (r[2] / (r[1] + r[2])) if (r[1] + r[2]) else 0))
n = max(len(srows), 1); top0 = dy + 100; step = min((dh - 100 - 70) / n, 36)
for i, (wh, a, b) in enumerate(srows):
    y = top0 + i * step + step / 2; tot = a + b; pct = round(b / tot * 100) if tot else 0
    T(rx + 26, y, wh, 12.5, INK, "bold")
    bx = rx + 120; bl = rw - 120 - 26 - 96
    rr(bx, y - 5, bl, 10, "#EEF2F7", r=5)
    if b: rr(bx, y - 5, max(b / tot * bl, 8), 10, BLUE, r=5)
    T(rx + rw - 26, y, f"{pct} %", 13, RED if pct < 10 else INK, "bold", "right")
    T(rx + rw - 26 - 52, y, f"{b}/{tot}", 11, MUTED, "regular", "right")
yy = top0 + n * step + 6
ax.plot([rx + 26, rx + rw - 26], [yy, yy], color=LINE, lw=1)
T(rx + 26, yy + 28, TXT["total"], 12.5, INK, "bold")
T(rx + rw - 26, yy + 28, f"{round(s_tot / open_tot * 100) if open_tot else 0} %", 14, INK, "bold", "right")
T(rx + rw - 26 - 52, yy + 28, f"{s_tot}/{open_tot}", 11, MUTED, "regular", "right")

fy = cy + ch + 34
T(M, fy, TXT["foot1"], 11.5, MUTED); T(M, fy + 22, TXT["foot2"], 11.5, MUTED)
fig.savefig(OUT, dpi=100, facecolor=BG); print(OUT, W, H)
