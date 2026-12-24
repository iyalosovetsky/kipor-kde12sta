# Схема Kipor KDE12E (основа нашого KDE12STA) + роз'єм ATS I/O з припущеннями й замірами,
# керування від Deye через проміжне реле, блок АВР і ключ за схемою KDE11000E/EA.
# Запуск: python3 schema.py schema.svg   (PNG робить render.sh)
import math
import sys

out = sys.argv[1] if len(sys.argv) > 1 else "schema.svg"
W, H = 2500, 5270

# ---------------------------------------------------------------- дані
# Жили подовжувального кабелю в тому порядку, як їх записано влітку:
# «проти годинникової стрілки з боку роз'єму». Початок відліку не записаний.
START = "A"            # ПРИПУЩЕННЯ: перша жила (червона) сидить на контакті A
OUTER = "ABCDEFGHJKLM"  # зовнішнє коло, проти годинникової з боку гнізд вилки
INNER = {"N": 179, "P": 251, "R": 323, "S": 35, "T": 107}  # кути за фото, жил немає

C = dict(red="#d62f2f", black="#3a3a3a", blue="#2456c8", brown="#8b4a2b", grey="#9a9a9a",
         green="#1e8a4c", orange="#f08a24", yellow="#f4d21f", white="#f4f4f4", pink="#f29bbd",
         yg="#2e9e4f", unk="#4a5560", purple="#8e44ad")

# ключ, назва, напруга, опір, клас опору, упевненість, припущення (2 рядки)
#   клас: src — джерело, gnd — земля, low — 0…1 Ом, k — кОм, m — МОм, open — обрив
#   упевненість: ok — замір однозначний; weak — припущення за характером заміру; none — не пояснено
#   Кольори кабелю з кольорами внутрішнього джгута не зіставляються — лише заміри.
WIRES = [
    ("red", "червона", "12,6 В", "", "src", "ok", ("+ АКБ (DC charging output)", "окрема колодка живлення; на схемі KDE11000E/EA теж Red")),
    ("yg", "жовто-зелена", "0 В", "", "gnd", "ok", ("корпус", "та сама колодка живлення; на схемі — Yellow green")),
    ("green", "зелена", "0,3 В", "23 кОм", "k", "none", ("сигнальна лінія модуля, 23 кОм", "призначення неясне")),
    ("yellow", "жовта", "1,4 В", "10 МОм", "m", "weak", ("вимірювальний вхід — пара з чорною (G)?", "поруч у ряду 2; кандидат на сигнал напруги мережі")),
    ("blue", "синя", "6,9 В", "обрив", "open", "weak", ("вихід модуля: обрив і «плаваючі» 6,9 В", "імовірно, команда в шафу АВР")),
    ("white", "біла", "0,9 В", "57 кОм", "k", "weak", ("сигнальна лінія, 57 кОм — як сіра (H)", "дві однакові лінії, хоча дроти до плати різні")),
    ("black", "чорна", "0,9 В", "5 МОм", "m", "weak", ("вимірювальний вхід — пара з жовтою (D)?", "поруч у ряду 2")),
    ("grey", "сіра", "0,9 В", "57 кОм", "k", "none", ("57 кОм, хоча дріт до плати чорний", "інші чорні (J, K) сидять на корпусі — перевірити")),
    ("brown", "коричнева", "0,1 В", "0 Ом", "low", "weak", ("корпус: чорний дріт, 0 Ом", "зворотний дріт сигналів")),
    ("pink", "рожева", "0,1 В", "0 Ом", "low", "weak", ("корпус: чорний дріт, 0 Ом", "зворотний дріт сигналів")),
    ("orange", "помаранчева", "0,1 В", "1 Ом", "low", "none", ("1 Ом до корпусу, хоча дріт червоний", "корпус чи низькоомна обмотка — перевірити")),
    (None, "пропуск", "", "", "none", "none", ("жили немає", "")),
]
# запис власника 2026-12-24: жила круглого роз'єму → колір дроту до плати, ряд і стовпець колодки 3 × 3
BOARD = {"green": ("green", "зелений", 3, 1), "yellow": ("brown", "коричневий", 2, 1), "blue": ("blue", "синій", 1, 1),
         "white": ("red", "червоний", 3, 2), "black": ("red", "червоний", 2, 2), "grey": ("black", "чорний", 1, 3),
         "brown": ("black", "чорний", 3, 3), "pink": ("black", "чорний", 2, 3), "orange": ("red", "червоний", 1, 2)}
_i0 = OUTER.index(START)
LETTER = {w[0]: OUTER[(_i0 + i) % 12] for i, w in enumerate(WIRES)}      # колір → літера
BYLETTER = {OUTER[(_i0 + i) % 12]: w for i, w in enumerate(WIRES)}

# ---------------------------------------------------------------- малювання
lay_wire, lay_part, lay_text = [], [], []


def text(x, y, s, size=13, anchor="start", fill="#111", weight="normal", extra="", lay=None):
    (lay_text if lay is None else lay).append(
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}" font-weight="{weight}" {extra}>{s}</text>')


def vtext(x, y, s, size=13, fill="#111", weight="normal"):
    text(x, y, s, size, "middle", fill, weight, f'transform="rotate(-90 {x} {y})"')


def wire(points, color, w=5, dashed=False, lay=None):
    L = lay_wire if lay is None else lay
    d = "M " + " L ".join(f"{x} {y}" for x, y in points)
    base = C["yg"] if color == "yg" else C.get(color, color)
    dash = ' stroke-dasharray="3 8"' if dashed else ""
    L.append(f'<path d="{d}" fill="none" stroke="#222" stroke-width="{w+3}" stroke-linejoin="round" stroke-linecap="round"{dash}/>')
    L.append(f'<path d="{d}" fill="none" stroke="{base}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{dash}/>')
    if color == "yg":
        L.append(f'<path d="{d}" fill="none" stroke="#f4d21f" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="9 11"/>')


def wire2(points, c1, c2, w=5):
    """Двоколірна жила: основний колір c1 зі смужками c2."""
    wire(points, c1, w)
    d = "M " + " L ".join(f"{x} {y}" for x, y in points)
    lay_wire.append(f'<path d="{d}" fill="none" stroke="{C[c2]}" stroke-width="{w}" stroke-linejoin="round" stroke-dasharray="10 12"/>')


def dot(x, y, r=7):
    lay_part.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#222"/>')


def block(x, y, w, h, fill, stroke, rx=10, dashed=False):
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    lay_part.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>')


def coil(cx, cy, w=50, h=56, label=None, side="left"):
    lay_part.append(f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" fill="#fff" stroke="#222" stroke-width="3"/>')
    lay_part.append(f'<path d="M {cx-w/2} {cy+h/2} L {cx+w/2} {cy-h/2}" stroke="#222" stroke-width="2"/>')
    if label:
        if side == "left":
            text(cx - w / 2 - 8, cy + 5, label, 14, "end", weight="bold")
        else:
            text(cx + w / 2 + 8, cy + 5, label, 14, weight="bold")


def fuse(cx, cy, label, vertical=False, lx=0, ly=0):
    w, h = (22, 60) if vertical else (70, 22)
    lay_part.append(f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="5" fill="#e9e9e9" stroke="#222" stroke-width="2.5"/>')
    if vertical:
        text(cx + 18 + lx, cy + 5 + ly, label, 12, fill="#333", weight="bold")
    else:
        text(cx + lx, cy - 18 + ly, label, 12, "middle", "#333", "bold")


def contact_v(x, y1, y2, closed=False):
    """Контакт у вертикальній лінії між y1 і y2."""
    lay_part.append(f'<rect x="{x-9}" y="{y1}" width="18" height="{y2-y1}" fill="#fff"/>')
    dx = 0 if closed else 17
    lay_part.append(f'<path d="M {x} {y2} L {x-dx} {y1+3}" stroke="#222" stroke-width="4" stroke-linecap="round"/>')
    lay_part.append(f'<circle cx="{x}" cy="{y1}" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/><circle cx="{x}" cy="{y2}" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/>')


def contact_h(x1, x2, y, closed=False):
    lay_part.append(f'<rect x="{x1}" y="{y-9}" width="{x2-x1}" height="18" fill="#fff"/>')
    dy = 0 if closed else 17
    lay_part.append(f'<path d="M {x1} {y} L {x2-3} {y-dy}" stroke="#222" stroke-width="4" stroke-linecap="round"/>')
    lay_part.append(f'<circle cx="{x1}" cy="{y}" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/><circle cx="{x2}" cy="{y}" r="4.5" fill="#fff" stroke="#222" stroke-width="2.5"/>')


def ground(x, y, lay=None):
    L = lay_part if lay is None else lay
    L.append(f'<path d="M {x} {y} v 14 M {x-20} {y+14} h 40 M {x-13} {y+22} h 26 M {x-6} {y+30} h 12" stroke="#222" stroke-width="4" fill="none" stroke-linecap="round"/>')


def badge(cx, cy, key):
    """Мітка: куди, за припущенням, іде контакт роз'єму ATS I/O."""
    w = BYLETTER[LETTER[key]]
    weak = w[5] != "ok"
    s = f"ATS·{LETTER[key]}" + ("?" if weak else "")
    bw = 66 if weak else 58
    dash = ' stroke-dasharray="5 4"' if weak else ""
    lay_text.append(f'<rect x="{cx-bw/2}" y="{cy-12}" width="{bw}" height="24" rx="12" fill="#fff" stroke="#7b3fa0" stroke-width="2.5"{dash}/>')
    text(cx, cy + 5, s, 13, "middle", "#5b2a7a", "bold")


# ================================================================= ЛІВА ЧАСТИНА: схема KDE12E
YL, YN, YE = 180, 290, 380
YON, YKEY, YP12, YPRE, YCH2, YCH, YST, YWT, YOIL = 700, 780, 840, 900, 950, 1000, 1070, 1140, 1200
YPLUS, YW, YG = 1060, 1130, 1390
KX = 1180  # лівий край контролера

text(40, 44, "Kipor KDE12STA — робоча схема за KDE16STA / KDE19STA (той самий модуль KI-MB(ATS)-C2) і роз'єм ATS I/O", 24, weight="bold")
text(40, 72, "Ліворуч — будова за схемою KDE16STA / KDE19STA (kde16ea.pdf, с. 33): модуль A0, дисплей A1, реле KA1–KA3. Кольорів дротів там немає — вони з KDE11000E/EA (document.pdf, с. 25). Праворуч — вилка кабелю ATS I/O із замірами.", 15, fill="#555")

# --- генератор
block(60, 110, 300, 235, "#1c4fa0", "#0d2c5e")
text(210, 138, "Генератор", 17, "middle", "#fff", "bold")
block(85, 170, 80, 150, "#e9eef8", "#0d2c5e", 6)
text(125, 252, "AVR", 18, "middle", "#0d2c5e", "bold")
text(125, 270, "KI-DAVR-95S", 10, "middle", "#0d2c5e")
text(185, 185, "головна обмотка", 12, fill="#dbe6fb")
text(185, 215, "обмотка збудження", 12, fill="#b9c8e6")
text(185, 235, "допоміжна обмотка", 12, fill="#b9c8e6")
text(185, 255, "вимірювальний відвід", 12, fill="#b9c8e6")
text(348, YL + 5, "L", 14, "end", "#fff", "bold")
text(348, YN + 5, "N", 14, "end", "#fff", "bold")

# --- силові лінії L, N, E
wire([(360, YL), (980, YL)], "red", 8)
wire([(1040, YL), (1505, YL)], "red", 8)
wire([(360, YN), (1505, YN)], "black", 8)
wire([(60, YE), (1505, YE)], "yg", 8)
wire([(60, YE), (60, YG)], "yg", 5)
text(400, YL - 12, "Red 10#", 12, fill="#555")
text(400, YN - 12, "Black 10#", 12, fill="#555")
text(930, YE - 12, "Yellow green 12#", 12, fill="#555")
text(66, 760, "Yellow green 18#", 11, fill="#555", extra='transform="rotate(-90 78 760)"')
# трансформатор струму
lay_part.append(f'<path d="M 700 {YL} a 15 17 0 0 1 30 0 a 15 17 0 0 1 30 0" fill="none" stroke="#222" stroke-width="4"/>')
text(730, YL - 28, "трансформатор струму", 12, "middle", "#333", "bold")
wire([(700, YL + 4), (700, 650), (KX, 650)], "grey", 4)
wire([(760, YL + 4), (760, 610), (KX, 610)], "grey", 4)
text(775, 642, "Gray 20# × 2", 11, fill="#555")
# відводи напруги
wire([(900, YL), (900, 520), (KX, 520)], "red", 4)
wire([(840, YN), (840, 560), (KX, 560)], "black", 4)
dot(900, YL); dot(840, YN)
text(915, 512, "Red 20#", 11, fill="#555")
text(915, 552, "Black 20#", 11, fill="#555")
# автомат
contact_h(980, 1040, YL)
text(1010, YL - 26, "автомат", 12, "middle", "#333", "bold")
# розетки
block(1130, 207, 160, 56, "#444", "#111", 8)
text(1210, 241, "розетки 2 × 16 А", 13, "middle", "#fff", "bold")
wire([(1170, YL), (1170, 207)], "red", 4); wire([(1170, 263), (1170, YN)], "black", 4)
wire([(1250, 263), (1250, YE)], "yg", 4)
dot(1170, YL); dot(1170, YN); dot(1250, YE)
# клеми виходу
for y, n in ((YL, "L"), (YN, "N"), (YE, "E")):
    lay_part.append(f'<circle cx="1515" cy="{y}" r="13" fill="#e7c65a" stroke="#7a6212" stroke-width="2"/><circle cx="1515" cy="{y}" r="5" fill="#555"/>')
    text(1538, y + 6, n, 17, weight="bold")
text(1515, YL - 26, "вихід", 12, "middle", "#333", "bold")

# --- AVR: живлення від шини ON і корпус
wire([(105, 345), (105, YON), (1010, YON)], "blue", 6)
wire([(145, 345), (145, YE)], "yg", 4); dot(145, YE)
text(665, YON - 11, "Blue 18# — шина «ON» (+12 В під час роботи)", 12, fill="#555")
# K1
wire([(250, YE), (250, YON)], "unk", 4); dot(250, YE); dot(250, YON)
coil(250, 540, label="KA1")
# захист AVR + K2 з діодом
wire([(400, YE), (400, YON)], "unk", 4); dot(400, YE); dot(400, YON)
contact_v(400, 430, 480)
text(420, 446, "A0 · на KDE12E —", 11, fill="#333"); text(420, 460, "захист AVR", 11, fill="#333")
wire([(400, 510), (462, 510), (462, 640), (400, 640)], "unk", 3)
dot(400, 510, 5); dot(400, 640, 5)
coil(400, 575, 44, 50, "K2")
lay_part.append('<path d="M 448 588 h 28 l -14 -24 z" fill="#222"/><path d="M 448 562 h 28" stroke="#222" stroke-width="3"/>')
# паливний електромагніт
wire([(610, YE), (610, 470)], "unk", 4); dot(610, YE)
wire([(640, 580), (640, YON)], "blue", 5); dot(640, YON)
block(545, 470, 130, 110, "#b3541e", "#5e2a0c")
text(610, 512, "паливний", 14, "middle", "#fff", "bold")
text(610, 532, "електромагніт", 14, "middle", "#fff", "bold")
text(610, 492, "KDE12E", 10, "middle", "#ffe0c9"); text(580, 572, "пуск", 11, "middle", "#ffe0c9"); text(640, 572, "утрим.", 11, "middle", "#ffe0c9")
# аварійна кнопка в шині ON
contact_h(1010, 1070, YON, closed=True)
text(1040, YON - 26, "аварійна кнопка", 12, "middle", "#333", "bold")
wire([(1070, YON), (KX, YON)], "green", 5)
text(1082, YON + 22, "Green 18#", 11, fill="#555")

# --- плюс АКБ, запобіжники, ключ
wire([(150, YKEY), (330, YKEY)], "red", 8)
text(165, YKEY - 12, "+ АКБ", 12, fill="#555")
wire([(330, YKEY), (330, YPLUS), (855, YPLUS)], "red", 6)
dot(330, YKEY); dot(330, YP12)
wire([(330, YKEY), (365, YKEY)], "red", 5)
fuse(400, YKEY, "FU1")
wire([(435, YKEY), (695, YKEY)], "white", 5)
text(450, YKEY + 22, "White 18#", 11, fill="#555")
# ключ на три положення (як на KDE11000E/EA, с. 25): ON — 1–2, START — 1–2–3
lay_part.append(f'<rect x="695" y="{YKEY-26}" width="80" height="52" rx="10" fill="#fff3f3" stroke="#b00020" stroke-width="3"/>')
for x, y in ((695, YKEY), (775, YKEY), (735, YKEY + 26)):
    lay_part.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="#b00020" stroke-width="2.5"/>')
text(735, YKEY - 34, "КЛЮЧ  OFF · ON · START", 14, "middle", "#b00020", "bold")
text(707, YKEY + 5, "1", 13, weight="bold"); text(763, YKEY + 5, "2", 13, "end", weight="bold"); text(735, YKEY + 14, "3", 13, "middle", weight="bold")
text(790, YKEY + 22, "ON: 1–2 · START: 1–2–3", 11, fill="#555")
wire([(775, YKEY), (KX, YKEY)], "orange", 5)
text(980, YKEY - 11, "Orange 18#", 12, fill="#555")
wire([(735, YKEY + 26), (735, 870), (832, 870), (832, YCH2)], "pink", 4)
text(842, 890, "START — лише сигнал модулю", 11, fill="#555")
wire([(330, YP12), (365, YP12)], "red", 5)
fuse(400, YP12, "FU2", ly=47)
wire([(435, YP12), (KX, YP12)], "white", 5)
text(540, YP12 - 11, "White 18# — Working Supply", 12, fill="#555")

# --- підігрів
wire([(150, YKEY), (150, 1090)], "red", 8)
fuse(150, 890, "", vertical=True)
text(168, 894, "FU4", 12, fill="#333", weight="bold")
block(100, 1068, 180, 84, "none", "#666", 8, dashed=True)
text(288, 1100, "KA3", 12, fill="#333", weight="bold"); text(288, 1115, "підігрів", 11, fill="#555")
contact_v(150, 1090, 1132)
wire([(150, 1132), (150, 1215)], "red", 8)
block(105, 1215, 90, 100, "#7a1f6b", "#3d0f36")
text(150, 1260, "свічки", 13, "middle", "#fff", "bold"); text(150, 1280, "підігріву", 13, "middle", "#fff", "bold")
wire([(150, 1315), (150, YG)], "yg", 5)
wire([(KX, YPRE), (235, YPRE), (235, 1082)], "green", 4)
coil(235, 1110, 40, 46)
wire([(235, 1133), (235, YG)], "yg", 4)
text(650, YPRE - 10, "Preheating Signal Output", 12, fill="#555")

# --- зарядка
block(250, 1180, 100, 140, "#1c4fa0", "#0d2c5e")
text(300, 1238, "зарядний", 13, "middle", "#fff", "bold"); text(300, 1256, "генератор", 13, "middle", "#fff", "bold")
text(300, 1276, "(маховик)", 11, "middle", "#b9c8e6")
wire([(350, 1210), (440, 1210)], "unk", 4); wire([(350, 1295), (440, 1295)], "unk", 4)
wire2([(KX, YCH), (400, YCH), (400, 1210)], "purple", "orange", 4); dot(400, 1210, 6)
wire([(832, YCH2), (KX, YCH2)], "pink", 4)
text(850, YCH - 10, "Purple orange 18# — AC voltage sample", 12, fill="#555")
text(850, YCH2 - 10, "Start Signal Input (на схемі — через дисплей A1)", 12, fill="#555")
block(440, 1185, 60, 140, "#2c6e49", "#143824")
vtext(475, 1255, "регулятор", 13, "#fff", "bold")
wire([(470, YPLUS), (470, 1185)], "red", 5); dot(470, YPLUS)
fuse(470, 1095, "", vertical=True)
text(490, 1099, "FU3", 12, fill="#333", weight="bold")
contact_v(470, 1132, 1172)
text(490, 1158, "контакт KA1", 12, fill="#333")
wire([(470, 1325), (470, YG)], "yg", 5)

# --- АКБ
wire([(640, YPLUS), (640, 1200)], "red", 6); dot(640, YPLUS)
lay_part.append('<path d="M 610 1200 h 60 M 624 1216 h 32 M 610 1250 h 60 M 624 1266 h 32" stroke="#222" stroke-width="5" stroke-linecap="round"/>')
wire([(640, 1268), (640, YG)], "yg", 5)
text(598, 1240, "АКБ 12 В", 13, "end", "#333", "bold")
text(486, YPLUS - 11, "Red 14#", 12, fill="#555")

# --- стартер
block(715, 1165, 190, 180, "none", "#666", 8, dashed=True)
text(810, 1362, "стартер", 13, "middle", "#333", "bold")
wire([(770, YPLUS), (770, 1195)], "red", 6); dot(770, YPLUS)
contact_v(770, 1195, 1235)
lay_part.append('<path d="M 770 1235 v 14" stroke="#222" stroke-width="4"/><circle cx="770" cy="1277" r="28" fill="#fff" stroke="#222" stroke-width="3"/>')
text(770, 1284, "M", 20, "middle", weight="bold")
wire([(770, 1305), (770, YG)], "yg", 5)
contact_v(855, 1075, 1115)
text(873, 1098, "конт. KA2", 12, fill="#333")
wire([(855, 1115), (855, 1200)], "green", 6)
wire([(855, YW), (580, YW), (580, 580)], "white", 5)
dot(855, YW)
coil(855, 1222, 40, 44)
text(864, 1264, "втяг.", 11, fill="#333"); text(864, 1278, "реле", 11, fill="#333")
wire([(855, 1244), (855, YG)], "yg", 4)
lay_part.append('<path d="M 835 1222 H 790" stroke="#555" stroke-width="2" stroke-dasharray="5 4"/>')
text(572, 672, "білий 1,5 · KDE12E", 11, "end", "#555")
text(873, 1114, "Green 14#", 11, fill="#555")

# --- K3, датчики
wire([(KX, YST), (950, YST), (950, 1185)], "grey", 4)
coil(950, 1213, 46, 52, "KA2", side="right")
wire([(950, 1239), (950, YG)], "yg", 4)
text(1010, YST - 10, "Gray 18#", 12, fill="#555")
wire([(KX, YWT), (1030, YWT), (1030, 1235)], "white", 4)
contact_v(1030, 1235, 1280)
wire([(1030, 1280), (1030, YG)], "yg", 4)
vtext(1012, 1330, "темп. води", 12, "#333", "bold")
text(1066, YWT - 10, "S2", 12, fill="#555")
wire([(KX, YOIL), (1100, YOIL), (1100, 1245)], "brown", 4)
contact_v(1100, 1245, 1290, closed=True)
wire([(1100, 1290), (1100, YG)], "yg", 4)
vtext(1082, 1338, "тиск масла", 12, "#333", "bold")
text(1108, YOIL - 10, "S1", 12, fill="#555")

# --- шина корпусу
wire([(60, YG), (1150, YG), (1150, 1300), (KX, 1300)], "yg", 6)
for x in (150, 235, 470, 640, 770, 855, 950, 1030, 1100):
    dot(x, YG)
ground(60, YG)
text(700, YG + 24, "корпус (Yellow green 18#)", 12, "middle", "#555")

# --- контролер
block(KX, 470, 220, 870, "#16335f", "#0a1c38", 12)
vtext(1380, 905, "A0 · МОДУЛЬ КЕРУВАННЯ KI-MB(ATS)-C2 · Smart Control Panel Module", 16, "#fff", "bold")
IN_C, OUT_C = "#39d98a", "#ff9f43"


def pin_dir(x, y, d, right=False):
    """Вивід контролера: трикутник усередину — вхід, назовні — вихід, кружок — корпус."""
    if d == "g":
        lay_part.append(f'<circle cx="{x}" cy="{y}" r="7" fill="#e7c65a" stroke="#7a6212" stroke-width="1.5"/>')
        return
    inward = (d == "in")
    to_right = inward != right            # вістря праворуч?
    a, b = (x - 10, x + 11) if to_right else (x + 10, x - 11)
    lay_part.append(f'<path d="M {a} {y-10} L {b} {y} L {a} {y+10} Z" fill="{IN_C if inward else OUT_C}" stroke="#111" stroke-width="2" stroke-linejoin="round"/>')


pins = [(520, "напруга L", "in"), (560, "напруга N", "in"), (610, "струм", "in"), (650, "струм", "in"),
        (YON, "ON · робота", "out"), (YKEY, "ON / +12 В", "in"), (YP12, "+ АКБ", "in"), (YPRE, "підігрів → KA3", "out"),
        (YCH2, "Start Signal", "in"), (YCH, "Charging In", "in"), (YST, "стартер → KA2", "out"),
        (YWT, "t° води S2", "in"), (YOIL, "масло S1", "in"), (1300, "корпус", "g")]
for y, s_, d in pins:
    pin_dir(KX, y, d)
    text(KX + 18, y + 5, s_, 13, fill="#fff", weight="bold")
    if d != "g":
        text(KX + 140, y + 21 if y in (YP12, YCH, YOIL, YPRE, YWT) else y + 5, "вхід" if d == "in" else "вихід", 11, fill=IN_C if d == "in" else OUT_C, weight="bold")
badge(KX + 152, YP12, "red")
badge(KX + 152, YCH, "orange")
badge(KX + 152, YOIL, "brown")
badge(KX + 152, 1300, "yg")
# Jerk signal input: другий контакт аварійної кнопки SB
RX = KX + 220
wire([(RX, 540), (1480, 540), (1480, 556)], "purple", 4)
wire([(1480, 604), (1480, 620), (RX, 620)], "purple", 4)
contact_v(1480, 556, 604)
text(1412, 526, "Abnormal Signal Input · Purple 20#", 11, fill="#555")
text(1500, 576, "SB — 2-й контакт", 11, fill="#333"); text(1500, 590, "аварійної кнопки", 11, fill="#333")
pin_dir(RX, 540, "in", right=True); pin_dir(RX, 620, "in", right=True)
# Controlling signal — до блока АВР
lay_wire.append(f'<path d="M {RX} 860 H 1500" stroke="#5b3f8c" stroke-width="14"/>')
pin_dir(RX, 860, "g")
text(1412, 842, "Controlling signal", 11, fill="#555"); text(1412, 884, "до блока АВР — смуга внизу", 11, fill="#555")
# дисплей
block(1440, 980, 100, 280, "#16335f", "#0a1c38", 10)
vtext(1496, 1120, "A1 · ДИСПЛЕЙ KI-MB(ATS)-D2-1", 15, "#fff", "bold")
lay_wire.append(f'<path d="M {RX} 1180 H 1440" stroke="#222" stroke-width="16"/>')

# --- примітки під схемою
NY = 1446
text(40, NY, "Що тут звідки", 16, weight="bold")
notes = ["будова — KDE16STA / KDE19STA: той самий модуль KI-MB(ATS)-C2, ключ OFF / ON / START, свічки підігріву, датчики S1 і S2; частини АВР на тій схемі немає;",
         "кольори й калібри дротів — з KDE11000E/EA, у нашому генераторі не звірені; паливний електромагніт із двома обмотками, K2 і A0-захист — з KDE12E;",
         "блок АВР (смуга внизу) — за KDE11000E/EA; у нас 9 жил ATS I/O ідуть на колодку 3 × 3 плати керування, тож блок АВР, імовірно, у зовнішній шафі; регулятор напруги в нас — KI-DAVR-95S."]
for i, s_ in enumerate(notes):
    text(54, NY + 26 + i * 22, "• " + s_, 14, fill="#333")
text(40, NY + 96, "Напрямок виводів модуля: зелений трикутник усередину — вхід, помаранчевий назовні — вихід (за підписами оригіналу: output / input / sample).", 13, fill="#666")
text(40, NY + 116, "Тонкі темно-сірі лінії — дроти без підпису кольору. Механічні зв'язки реле не показані: котушка й контакт підписані однаково (KA1, KA2, K2).", 13, fill="#666")

text(40, NY + 136, "Мітка «фото» — деталь знайдено на знімках нашого генератора 2026-12-24 (за виглядом і кольорами дротів, без замірів); «фото?» — ножові запобіжники є, але який котрий — не встановлено.", 13, fill="#1f7a3d")


def photo(cx, cy, weak=False):
    """Мітка: деталь видно на фото нашого генератора (смуга «Відсік з торця генератора» внизу)."""
    bw = 52 if weak else 46
    dash = ' stroke-dasharray="4 3"' if weak else ""
    lay_text.append(f'<rect x="{cx-bw/2}" y="{cy-10}" width="{bw}" height="20" rx="10" fill="#e8f6ec" stroke="#1f7a3d" stroke-width="2"{dash}/>')
    text(cx, cy + 4, "фото?" if weak else "фото", 11, "middle", "#1f7a3d", "bold")


photo(190, 568)            # KA1
photo(999, 1188)           # KA2
photo(350, 1096)           # KA3
photo(KX + 110, 492)       # модуль A0
photo(452, 758, True)      # FU1
photo(450, 866, True)      # FU2
photo(513, 1120, True)     # FU3

# ================================================================= ПРАВА ЧАСТИНА: роз'єм ATS I/O
PX = 1640
lay_part.append(f'<path d="M {PX-36} 100 V 1575" stroke="#ccc" stroke-width="2" stroke-dasharray="6 6"/>')
text(PX, 128, "Роз'єм ATS I/O — MIL 20-29, 17 контактів", 19, weight="bold")
text(PX, 150, "Торець вилки кабелю (з гніздами), як на фото photos/ats-plug-face.png", 13, fill="#555")

CXc, CYc = PX + 190, 345
lay_part.append(f'<circle cx="{CXc}" cy="{CYc}" r="165" fill="#2f3430" stroke="#111" stroke-width="3"/>')
lay_part.append(f'<circle cx="{CXc}" cy="{CYc}" r="150" fill="none" stroke="#555" stroke-width="2"/>')
lay_part.append(f'<circle cx="{CXc}" cy="{CYc}" r="126" fill="#ecd6c3" stroke="#8d7763" stroke-width="2"/>')
lay_part.append(f'<rect x="{CXc-150}" y="{CYc-9}" width="22" height="18" fill="#111"/>')
text(CXc, CYc + 6, "20-29", 13, "middle", "#8d7763", "bold")


def pol(r, deg):
    a = math.radians(deg)
    return CXc + r * math.cos(a), CYc - r * math.sin(a)


for i, l in enumerate(OUTER):
    ang = 173 + 30 * i
    x, y = pol(98, ang)
    w = BYLETTER[l]
    if w[0]:
        col = C["yg"] if w[0] == "yg" else C[w[0]]
        lay_part.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="{col}" stroke="#222" stroke-width="2"/>')
        if w[0] == "yg":
            lay_part.append(f'<path d="M {x-12:.1f} {y+12:.1f} L {x+12:.1f} {y-12:.1f}" stroke="#f4d21f" stroke-width="9"/>')
            lay_part.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="none" stroke="#222" stroke-width="2"/>')
        lay_part.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#2b2b2b"/>')
    else:
        lay_part.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="#f7efe6" stroke="#8d7763" stroke-width="2" stroke-dasharray="4 3"/>')
        lay_part.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#b9a995"/>')
    lx, ly = pol(188, ang)
    text(round(lx, 1), round(ly + 7, 1), l, 19, "middle", weight="bold")
for l, ang in INNER.items():
    x, y = pol(46, ang)
    lay_part.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="#f7efe6" stroke="#8d7763" stroke-width="2" stroke-dasharray="4 3"/>')
    lay_part.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#b9a995"/>')
    lx, ly = pol(72, ang)
    text(round(lx, 1), round(ly + 5, 1), l, 13, "middle", "#6b5a49", "bold")

# пояснення праворуч від роз'єму
EXx = PX + 425
ex = [("Зовнішнє коло A…M", "bold", "#111"), ("11 жил і один пропуск; колір кільця — колір жили", "normal", "#333"),
      ("", "", ""), ("Внутрішнє коло N, P, R, S, T", "bold", "#111"), ("жил немає (у кабелі не дзвоняться)", "normal", "#333"),
      ("", "", ""), ("Усередині генератора — запис 2026-12-24", "bold", "#111"),
      ("A, B — колодка живлення на 2 контакти;", "normal", "#333"), ("C…L — колодка 3 × 3 на плату керування:", "normal", "#333")]
for i, (s, wgt, col) in enumerate(ex):
    if s:
        text(EXx, 210 + i * 22, s, 14, fill=col, weight=wgt)
# колодка 3 × 3: клітинка — колір дроту до плати, літера — контакт круглого роз'єму
GX0, GY0, GCW, GCH = EXx + 52, 418, 52, 30
for c_ in range(3):
    text(GX0 + c_ * GCW + GCW / 2, GY0 - 8, f"ст. {c_+1}", 11, "middle", "#666")
for r_ in range(3):
    text(GX0 - 8, GY0 + r_ * GCH + 20, f"ряд {r_+1}", 11, "end", "#666")
for key_, (bcol, bname, r_, c_) in BOARD.items():
    gx, gy = GX0 + (c_ - 1) * GCW, GY0 + (r_ - 1) * GCH
    lay_part.append(f'<rect x="{gx+2}" y="{gy+2}" width="{GCW-4}" height="{GCH-4}" rx="5" fill="{C[bcol]}" stroke="#222" stroke-width="2"/>')
    text(gx + GCW / 2, gy + 21, LETTER[key_], 15, "middle", "#fff", "bold")
for i, s in enumerate(("клітинка — колір дроту", "до плати; літера —", "контакт круглого", "роз'єму; ряди й стовпці —", "як записав власник")):
    text(GX0 + 3 * GCW + 14, GY0 + 14 + i * 17, s, 12, fill="#555")
# легенда міток
ly0 = 548
lay_text.append(f'<rect x="{EXx}" y="{ly0-12}" width="58" height="24" rx="12" fill="#fff" stroke="#7b3fa0" stroke-width="2.5"/>')
text(EXx + 29, ly0 + 5, "ATS·J", 13, "middle", "#5b2a7a", "bold")
text(EXx + 70, ly0 + 5, "замір однозначний", 13, fill="#333")
lay_text.append(f'<rect x="{EXx}" y="{ly0+22}" width="66" height="24" rx="12" fill="#fff" stroke="#7b3fa0" stroke-width="2.5" stroke-dasharray="5 4"/>')
text(EXx + 33, ly0 + 39, "ATS·F?", 13, "middle", "#5b2a7a", "bold")
text(EXx + 78, ly0 + 39, "припущення за характером заміру", 13, fill="#333")

# таблиця: жила → напруга → опір до корпусу → припущення
TY0, DY = 668, 56
XL, XW1, XW2, XR1, XR2, XRAIL, XT = PX + 22, PX + 50, PX + 250, PX + 250, PX + 360, PX + 410, PX + 440
text(XL - 14, TY0 - 46, "конт.", 12, fill="#666", weight="bold")
text(XW1, TY0 - 46, "жила, напруга до корпусу", 12, fill="#666", weight="bold")
text(XR1 + 55, TY0 - 46, "опір до корпусу", 12, "middle", "#666", "bold")
text(XT, TY0 - 46, "що це за лінія (за замірами й розкладкою)", 12, fill="#666", weight="bold")
RFILL = {"low": "#ffd7d2", "k": "#fff0c2", "m": "#dfe9fb"}
rail_y = []
for i, l in enumerate(OUTER):
    key, name, u, r, cls, conf, (a1, a2) = BYLETTER[l]
    y = TY0 + i * DY
    lay_part.append(f'<circle cx="{XL}" cy="{y}" r="16" fill="#fff" stroke="#222" stroke-width="2.5"/>')
    text(XL, y + 6, l, 17, "middle", weight="bold")
    if key is None:
        lay_wire.append(f'<path d="M {XW1} {y} H {XW2}" stroke="#aaa" stroke-width="3" stroke-dasharray="6 6"/>')
        text(XW1 + 6, y - 11, "пропуск — жили немає", 13, fill="#777")
        continue
    wire([(XW1, y), (XW2, y)], key, 7)
    text(XW1 + 4, y - 12, name, 13, fill="#222", weight="bold")
    text(XW2 - 6, y - 12, u, 14, "end", "#111", "bold")
    if key in BOARD:
        bcol, bname, r_, c_ = BOARD[key]
        lay_part.append(f'<rect x="{XW1+4}" y="{y+9}" width="12" height="12" rx="2" fill="{C[bcol]}" stroke="#222" stroke-width="1.5"/>')
        text(XW1 + 22, y + 20, f"плата: {bname} · р. {r_}, ст. {c_}", 11, fill="#555")
    else:
        text(XW1 + 4, y + 20, "колодка живлення, 2 конт.", 11, fill="#555")
    if cls == "src":
        lay_part.append(f'<rect x="{XR1}" y="{y-14}" width="{XR2-XR1}" height="28" rx="6" fill="#d9f2dd" stroke="#2a7a3a" stroke-width="2"/>')
        text((XR1 + XR2) / 2, y + 5, "джерело", 13, "middle", "#1d5a2a", "bold")
    elif cls == "gnd":
        wire([(XW2, y), (XRAIL, y)], "yg", 7)
        text((XR1 + XR2) / 2, y - 12, "це і є корпус", 12, "middle", "#555")
        rail_y.append(y)
    elif cls == "open":
        lay_wire.append(f'<path d="M {XW2} {y} H {XR1+38} M {XR2-38} {y} H {XRAIL}" stroke="#222" stroke-width="4"/>')
        lay_part.append(f'<circle cx="{XR1+38}" cy="{y}" r="5" fill="#fff" stroke="#222" stroke-width="2.5"/><circle cx="{XR2-38}" cy="{y}" r="5" fill="#fff" stroke="#222" stroke-width="2.5"/>')
        text((XR1 + XR2) / 2, y - 12, "обрив (∞)", 13, "middle", "#111", "bold")
        rail_y.append(y)
    else:
        lay_wire.append(f'<path d="M {XW2} {y} H {XRAIL}" stroke="#222" stroke-width="4"/>')
        lay_part.append(f'<rect x="{XR1+8}" y="{y-14}" width="{XR2-XR1-16}" height="28" fill="{RFILL[cls]}" stroke="#222" stroke-width="2.5"/>')
        text((XR1 + XR2) / 2, y + 5, r, 14, "middle", "#111", "bold")
        rail_y.append(y)
    fill = {"ok": "#111", "weak": "#333", "none": "#555"}[conf]
    mark = {"ok": "✔ ", "weak": "", "none": ""}[conf]
    text(XT, y - 3 if a2 else y + 5, mark + a1, 14, fill=fill, weight="bold" if conf == "ok" else "normal")
    if a2:
        text(XT, y + 15, a2, 12, fill="#777")
lay_wire.append(f'<path d="M {XRAIL} {min(rail_y)} V {max(rail_y)+40}" stroke="#222" stroke-width="5" stroke-linecap="round"/>')
for y in rail_y:
    lay_part.append(f'<circle cx="{XRAIL}" cy="{y}" r="5.5" fill="#222"/>')
ground(XRAIL, max(rail_y) + 40)
# клас опору
QY = TY0 + 12 * DY + 30
for j, (cls, s) in enumerate((("low", "0…1 Ом — на корпусі через контакт або обмотку"), ("k", "кОм — вхід електроніки"),
                             ("m", "МОм — високоомний вимірювальний вхід"))):
    lay_part.append(f'<rect x="{PX}" y="{QY+j*24-13}" width="34" height="18" fill="{RFILL[cls]}" stroke="#222" stroke-width="2"/>')
    text(PX + 44, QY + j * 24 + 1, s, 13, fill="#333")
text(PX, QY + 84, "Заміри — зі збережених записів (літо 2026). Умови (ключ ON чи OFF, двигун) у записах не вказані.", 13, fill="#666")
text(PX, QY + 104, "Відлік «червона = A» був припущенням (START у schema.py); запис від 2026-12-24 дає ті самі літери C…L.", 13, fill="#666")


# ================================================================= НИЖНЯ ЧАСТИНА: керування від Deye
DY0 = 1600
lay_part.append(f'<path d="M 40 {DY0} H {W-40}" stroke="#ccc" stroke-width="2" stroke-dasharray="6 6"/>')
text(40, DY0 + 44, "Варіант через АВР (запасний): Deye G-start → проміжне реле → вхід контролю мережі Kipor", 22, weight="bold")
text(40, DY0 + 70, "Не зібрано. Потребує, щоб панель постійно була ввімкнена в AUTO — без підзарядки це садить акумулятор; основний план — два реле на ключ, смуга внизу. Вхід контролю мережі, судячи з розкладки роз'єму, — низьковольтний сигнал, а не прямі 230 В: цю смугу треба переглянути.", 15, fill="#555")

# --- Deye
DX, DT, DW, DH = 60, 1700, 460, 360
DR = DX + DW
block(DX, DT, DW, DH, "#0f5c63", "#06343a", 12)
text(DX + 24, DT + 36, "Інвертор Deye", 19, fill="#fff", weight="bold")
text(DX + 24, DT + 58, "SUN-3.6…10K-SG05LP1", 13, fill="#bfe6e9")
text(DX + 24, DT + 100, "GRID ← мережа", 13, fill="#bfe6e9")
text(DX + 24, DT + 122, "АКБ 48 В", 13, fill="#bfe6e9")
text(DX + 24, DT + 172, "Battery Setup:", 13, fill="#fff", weight="bold")
text(DX + 24, DT + 192, "Gen Charge ✔  Gen Signal ✔", 13, fill="#bfe6e9")
text(DX + 24, DT + 212, "Start = 30 % (поріг пуску)", 13, fill="#bfe6e9")
YGL, YGN, YLN, YLL, YS5, YS6 = 1735, 1765, 1815, 1860, 1970, 2010
for y, n in ((YGL, "GEN  L"), (YGN, "GEN  N"), (YLN, "LOAD  N"), (YLL, "LOAD  L"), (YS5, "5"), (YS6, "6")):
    lay_part.append(f'<circle cx="{DR}" cy="{y}" r="8" fill="#e7c65a" stroke="#7a6212" stroke-width="1.5"/>')
    text(DR - 16, y + 5, n, 13, "end", "#fff", "bold")
text(DX + 24, 1960, "функціональний порт", 12, fill="#bfe6e9")
text(DX + 24, 1982, "G-start (5, 6)", 14, fill="#fff", weight="bold")
text(DX + 24, 2002, "сухий контакт,", 12, fill="#bfe6e9")
text(DX + 24, 2018, "нормально розімкнений", 12, fill="#bfe6e9")
lay_part.append(f'<path d="M {DR-40} {YS5} H {DR-90} V {YS5+6} M {DR-40} {YS6} H {DR-90} V {YS6-6}" stroke="#fff" stroke-width="3" fill="none"/>')
lay_part.append(f'<path d="M {DR-90} {YS6-6} L {DR-106} {YS5+8}" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/>')
lay_part.append(f'<circle cx="{DR-90}" cy="{YS5+6}" r="4" fill="#0f5c63" stroke="#fff" stroke-width="2"/><circle cx="{DR-90}" cy="{YS6-6}" r="4" fill="#0f5c63" stroke="#fff" stroke-width="2"/>')

# --- Kipor
GX, GW = 1500, 400
block(GX, DT, GW, DH, "#f2c230", "#8a6a00", 12)
text(GX + GW - 24, DT + 36, "Kipor KDE12STA", 19, "end", "#3a2c00", "bold")
text(GX + GW - 24, DT + 58, "панель у режимі AUTO", 13, "end", "#5a4500")
for y, n in ((YGL, "вихід L"), (YGN, "вихід N"), (YLN, "вхід мережі N"), (YLL, "вхід мережі L")):
    lay_part.append(f'<circle cx="{GX}" cy="{y}" r="8" fill="#e7c65a" stroke="#7a6212" stroke-width="1.5"/>')
    text(GX + 16, y + 5, n, 13, fill="#3a2c00", weight="bold")
text(GX + 150, YLN + 5, "← ATS I/O, пара «контроль мережі»", 12, fill="#5a4500")
text(GX + 150, YLL + 5, "← літери ще не знайдені (? ?)", 12, fill="#b00020", weight="bold")
text(GX + 24, 1930, "Логіка контролера в AUTO:", 13, fill="#3a2c00", weight="bold")
text(GX + 24, 1952, "на вході є 230 В → двигун стоїть;", 13, fill="#3a2c00")
text(GX + 24, 1972, "напруги немає понад 3 с → пуск (до 3 спроб);", 13, fill="#3a2c00")
text(GX + 24, 1992, "напруга повернулась на 6 с → зупинка.", 13, fill="#3a2c00")
text(GX + 24, 2030, "Силовий вихід — із клемної колодки, не з розеток.", 12, fill="#5a4500")

# --- силовий кабель генератор → порт GEN
wire([(DR, YGL), (GX, YGL)], "red", 9)
wire([(DR, YGN), (GX, YGN)], "blue", 9)
text(1010, YGL - 14, "силовий кабель генератор → порт GEN (мідь від 6 мм², автомат 2P C40)", 13, "middle", "#555")

# --- «мережа» для Kipor: 230 В з виходу LOAD через нормально замкнений контакт реле
wire([(DR, YLN), (GX, YLN)], "blue", 5)
wire([(DR, YLL), (600, YLL)], "red", 5)
fuse(635, YLL, "запобіжник 1–2 А", ly=44)
wire([(670, YLL), (850, YLL)], "red", 5)
contact_h(850, 920, YLL, closed=True)
wire([(920, YLL), (GX, YLL)], "red", 5)
text(1210, YLL - 12, "230 В «мережа є» — поки реле відпущене", 13, "middle", "#555")
block(790, 1838, 190, 207, "none", "#666", 8, dashed=True)
text(885, 2066, "проміжне реле", 14, "middle", "#333", "bold")
text(885, 2084, "котушка 12 В, контакт нормально замкнений", 12, "middle", "#555")
text(934, YLL + 24, "НЗ", 12, fill="#333", weight="bold")
coil(840, 1990)
lay_part.append('<path d="M 865 1975 H 885 V 1870" stroke="#555" stroke-width="2" stroke-dasharray="5 4" fill="none"/>')
# коло котушки: +12 В → G-start → котушка → мінус
block(590, 2050, 120, 50, "#444", "#111", 8)
text(650, 2082, "12 В =", 15, "middle", "#fff", "bold")
text(608, 2046, "+", 15, "end", weight="bold"); text(694, 2046, "−", 15, weight="bold")
text(650, 2120, "напр. RSD_12V_out (17+, 18−) інвертора або окремий блок", 12, "middle", "#555")
wire([(610, 2050), (610, YS5), (DR, YS5)], "red", 4)
wire([(DR, YS6), (560, YS6), (560, 1935), (840, 1935), (840, 1962)], "orange", 4)
wire([(840, 2018), (840, 2035), (690, 2035), (690, 2050)], "black", 4)

# --- як це працює
HX = 1950
text(HX, 1722, "Як це працює", 16, weight="bold")
steps = ["1. АКБ розрядилась до порога Start — Deye замикає G-start.",
         "2. Реле спрацьовує, контакт НЗ знімає 230 В з входу Kipor.",
         "3. Kipor бачить «мережа зникла» і заводиться сам;",
         "    Deye бере енергію з порту GEN.",
         "4. Deye розмикає G-start — 230 В повертається,",
         "    Kipor глушить двигун."]
for i, t_ in enumerate(steps):
    text(HX, 1750 + i * 22, t_, 14, fill="#333")
text(HX, 1904, "Увага", 15, fill="#b00020", weight="bold")
warn = ["Якщо інвертор вимкнеться (на LOAD немає напруги),",
        "Kipor теж «побачить» зникнення мережі й заведеться.",
        "Не перемикати Kipor в AUTO, доки лінія не зібрана."]
for i, t_ in enumerate(warn):
    text(HX, 1928 + i * 21, t_, 13, fill="#333")
text(HX, 2010, "Не перевірено", 15, weight="bold")
unv = ["• яка пара ATS I/O — вхід контролю мережі;",
       "• що цей вхід — прямі 230 В: ПІД СУМНІВОМ — усі 9 жил",
       "   ідуть на низьковольтну колодку 3 × 3 плати;",
       "• навантаження контакту G-start (тому котушка 12 В);",
       "• чи вистачить струму RSD_12V_out для котушки."]
for i, t_ in enumerate(unv):
    text(HX, 2034 + i * 20, t_, 13, fill="#333")


# ================================================================= БЛОК АВР І КЛЮЧ: за схемою KDE11000E/EA
AY = 2150
lay_part.append(f'<path d="M 40 {AY} H {W-40}" stroke="#ccc" stroke-width="2" stroke-dasharray="6 6"/>')
text(40, AY + 44, "Блок АВР і ключ — за схемою KDE11000E/EA single phase (document.pdf, с. 25)", 22, weight="bold")
text(40, AY + 70, "Блок АВР — окремий модуль PLY-MB-ATS-S1 (у нашій родині — KI-MB-ATS-S…). У KDE12STA він, імовірно, стоїть у зовнішній шафі разом із контакторами й трансформатором: 9 жил ATS I/O ідуть прямо на плату керування, 2 — на акумулятор.", 15, fill="#555")
text(40, AY + 92, "Кольори — внутрішнього джгута Kipor (двоколірні жили); у подовжувальному кабелі жили однотонні, тож колір до кольору не зіставляється.", 15, fill="#555")


MX, MW = 1000, 330
MT, MB = AY + 112, AY + 662
block(MX, MT, MW, MB - MT, "#5b3f8c", "#2f1d52", 12)
text(MX + MW - 20, MT + 26, "БЛОК АВР", 18, "end", "#fff", "bold")
text(MX + MW - 20, MT + 42, "ATS controlling module", 11, "end", "#d9cdf0")
LX = 250


def pin(y, label, sub=None):
    lay_part.append(f'<circle cx="{MX}" cy="{y}" r="7" fill="#e7c65a" stroke="#7a6212" stroke-width="1.5"/>')
    text(MX + 16, y + 5, label, 13, fill="#fff", weight="bold")
    if sub:
        text(MX + 16, y + 21, sub, 11, fill="#d9cdf0")


def lbl(x, y, s_, anchor="start"):
    text(x, y, s_, 12, anchor, "#555")


# 1–2: +12 В і корпус
y1, y2 = AY + 165, AY + 195
wire([(MX, y1), (430, y1)], "red", 5); lbl(700, y1 - 9, "Red 20#")
block(LX, y1 - 18, 180, 36, "#444", "#111", 8); text(LX + 90, y1 + 6, "+ АКБ 12 В", 14, "middle", "#fff", "bold")
wire([(MX, y2), (520, y2)], "yg", 5); lbl(700, y2 + 20, "Yellow green 20#")
ground(520, y2)
pin(y1, "DC charging output"); pin(y2, "корпус")


def contactor(ya, name, role, c_in, n_in, c_mid, n_mid, c_ret, n_ret, nc_name, pin_a, pin_b):
    yb = ya + 32
    lay_part.append(f'<rect x="{LX}" y="{ya-12}" width="60" height="{yb-ya+24}" fill="#fff" stroke="#222" stroke-width="3"/>')
    lay_part.append(f'<path d="M {LX} {yb+12} L {LX+60} {ya-12}" stroke="#222" stroke-width="2"/>')
    text(LX - 10, ya + 12, name, 15, "end", weight="bold")
    text(LX - 10, ya + 30, role, 12, "end", "#555")
    wire2([(LX + 60, ya), (620, ya)], *c_mid); lbl(400, ya - 9, n_mid)
    contact_h(620, 690, ya, closed=True)
    text(655, ya - 14, nc_name + " (НЗ) — блокування", 11, "middle", "#333", "bold")
    wire2([(690, ya), (MX, ya)], *c_in); lbl(830, ya - 9, n_in)
    wire2([(LX + 60, yb), (MX, yb)], *c_ret); lbl(830, yb + 20, n_ret)
    pin(ya, pin_a); pin(yb, pin_b)


contactor(AY + 255, "KM1", "контактор мережі", ("brown", "blue"), "Brown blue 20#", ("orange", "blue"), "Orange blue 20#",
          ("purple", "grey"), "Purple gray 20#", "KM2", "Citizen supplying output", "живлення котушки KM1")
contactor(AY + 345, "KM2", "контактор генератора", ("yellow", "blue"), "Yellow blue 20#", ("pink", "blue"), "Pink blue 20#",
          ("purple", "black"), "Purple black 20#", "KM1", "Generator supplying output", "живлення котушки KM2")

# 7–8: зарядка АКБ від мережі, ~15 В
y7, y8 = AY + 435, AY + 467
block(560, y7 - 16, 130, y8 - y7 + 32, "#e9e9e9", "#222", 6)
text(625, y7 + 14, "TC", 15, "middle", weight="bold"); text(625, y7 + 32, "220 / 15 В", 12, "middle", "#333")
wire([(690, y7), (MX, y7)], "unk", 3)
wire2([(690, y8), (MX, y8)], "blue", "white"); lbl(830, y8 + 20, "Blue white 20#")
wire2([(560, y7), (440, y7)], "orange", "white"); lbl(445, y7 - 9, "Orange white 20#")
contact_h(370, 440, y7); text(405, y7 - 24, "KM1", 11, "middle", "#333", "bold")
wire([(370, y7), (LX, y7)], "unk", 3); wire([(560, y8), (LX, y8)], "unk", 3)
text(LX - 10, y7 + 21, "~220 В з мережі", 13, "end", "#333")
pin(y7, "AC charging input"); pin(y8, "~15 В — зарядка АКБ")

# 9–10: вхід контролю мережі
y9, y10 = AY + 525, AY + 557
wire2([(MX, y9), (LX, y9)], "red", "white"); lbl(700, y9 - 9, "Red white 20#")
wire2([(MX, y10), (LX, y10)], "black", "white"); lbl(700, y10 + 20, "Black white 20#")
for y in (y9, y10):
    lay_part.append(f'<circle cx="{LX}" cy="{y}" r="9" fill="#fff" stroke="#222" stroke-width="3"/>')
text(LX - 18, y9 + 12, "МЕРЕЖА", 15, "end", weight="bold")
text(LX - 18, y9 + 30, "затискачі N і M", 12, "end", "#555")
text(300, (y9 + y10) / 2 + 5, "230 В напряму, без трансформатора — це і є «вхід контролю мережі»", 13, fill="#b00020", weight="bold")
pin(y9, "Citizen AC input"); pin(y10, "230 В — контроль мережі")

# 11–12: напруга генератора
y11, y12 = AY + 606, AY + 638
wire([(MX, y11), (LX, y11)], "red", 5); lbl(700, y11 - 9, "Red 20#")
wire([(MX, y12), (LX, y12)], "black", 5); lbl(700, y12 + 20, "Black 20#")
for y in (y11, y12):
    lay_part.append(f'<circle cx="{LX}" cy="{y}" r="9" fill="#fff" stroke="#222" stroke-width="3"/>')
text(LX - 18, y11 + 12, "ГЕНЕРАТОР", 15, "end", weight="bold")
text(LX - 18, y11 + 30, "L і N, ті самі, що Voltage sample", 12, "end", "#555")
pin(y11, "Generator AC signal"); pin(y12, "230 В — напруга генератора")

# кабель до панелі
lay_wire.append(f'<path d="M {MX+MW} {AY+300} H 1440" stroke="#222" stroke-width="14"/>')
block(1440, AY + 225, 170, 150, "#16335f", "#0a1c38", 10)
text(1525, AY + 290, "ПАНЕЛЬ", 16, "middle", "#fff", "bold")
text(1525, AY + 312, "Digital panel display", 12, "middle", "#c9d6ee")
text(1385, AY + 280, "Controlling signal", 12, "middle", "#555")
for i_, t_ in enumerate(["Лінії генератора (2) лишаються", "всередині. На роз'єм мають іти 10:", "+ АКБ, корпус, KM1 × 2, KM2 × 2,", "зарядка × 2, мережа × 2.", "У нашому кабелі — 11 жил."]):
    text(1350, AY + 430 + i_ * 21, t_, 13, fill="#333")

# --- ключ SA
KX0, KY0 = 1760, AY + 150
text(KX0, KY0, "Ключ SA — 5 контактів: OFF / ON / START (така сама таблиця на KDE16STA)", 17, weight="bold")
tx, ty, cw, rh, lw = KX0, KY0 + 22, 70, 38, 100
rows = [("OFF", (4, 5)), ("ON", (1, 2)), ("START", (1, 2, 3))]
lay_part.append(f'<rect x="{tx}" y="{ty}" width="{lw+5*cw}" height="{rh*4}" fill="#fff" stroke="#222" stroke-width="2"/>')
for i in range(1, 4):
    lay_part.append(f'<path d="M {tx} {ty+i*rh} h {lw+5*cw}" stroke="#222" stroke-width="1.5"/>')
for j in range(5):
    lay_part.append(f'<path d="M {tx+lw+j*cw} {ty} v {rh*4}" stroke="#222" stroke-width="1.5"/>')
    text(tx + lw + j * cw + cw / 2, ty + 26, str(j + 1), 16, "middle", weight="bold")
for i, (nm, cs) in enumerate(rows):
    yy = ty + (i + 1) * rh + rh / 2
    text(tx + lw / 2, yy + 6, nm, 15, "middle", weight="bold")
    xs = [tx + lw + (c - 1) * cw + cw / 2 for c in cs]
    lay_part.append(f'<path d="M {xs[0]} {yy} H {xs[-1]}" stroke="#b00020" stroke-width="4"/>')
    for x in xs:
        lay_part.append(f'<circle cx="{x}" cy="{yy}" r="7" fill="#fff" stroke="#b00020" stroke-width="3"/>')
ky = ty + rh * 4 + 34
for i, (c, t_) in enumerate([("red", "1 — «+» АКБ через запобіжник FU1 (White 18#)"),
                             ("orange", "2 — Orange 18# → панель, входи ON / +12 В"),
                             ("pink", "3 — сигнал «пуск» модулю (Start Signal Input);"),
                             (None, "     на KDE11000E цей дріт (Pink 20#) ще й іде на втягувальне реле"),
                             (None, "4, 5 — замкнені в OFF; на схемі дротів до них немає")]):
    if c:
        lay_part.append(f'<rect x="{KX0}" y="{ky+i*24-12}" width="26" height="12" rx="3" fill="{C[c]}" stroke="#222" stroke-width="1.5"/>')
    text(KX0 + 36, ky + i * 24, t_.strip(), 14, fill="#333")
ky2 = ky + 5 * 24 + 20
text(KX0, ky2, "Запасний шлях — імітувати ключ двома реле", 15, weight="bold")
for i, t_ in enumerate(["• реле «запалювання» замикає 1–2 і тримає, поки генератор працює;",
                        "• реле «стартер» замикає 1–3 на кілька секунд;",
                        "• зупинка — розімкнути 1–2.",
                        "За схемою KDE16STA підігрів і стартер вмикає сам модуль (KA3, KA2)."]):
    text(KX0, ky2 + 24 + i * 22, t_, 13, fill="#333")
text(KX0, ky2 + 130, "Не перевірено: кольори й нумерацію на нашому ключі треба звірити на місці.", 13, fill="#b00020")
text(KX0, ky2 + 152, "Трифазна KDE12000EA3/TA3 (с. 29) має такий самий блок АВР і такий самий ключ.", 13, fill="#555")

# ================================================================= КОЛОДКИ МОДУЛІВ: за фото продавців
CY0 = 2850
lay_part.append(f'<path d="M 40 {CY0} H {W-40}" stroke="#ccc" stroke-width="2" stroke-dasharray="6 6"/>')
text(40, CY0 + 44, "Колодки модулів — за фото й відео продавців: ідея компонування, не наш екземпляр", 22, weight="bold")
text(40, CY0 + 70, "Зіставлено групи ліній і ті кольори, що збігаються з підписаними на схемі KDE11000E/EA. Кольори й розкладка в нашому генераторі можуть бути трохи інші.", 15, fill="#555")


def conn_face(x, cy, cols, rows, kind, n=None):
    """Колодка з лицьового боку. kind: m — штирі, f — гніздо, wide — два широкі ножі, t — 2 + 1.
    n — скільки контактів зайнято (решта місць порожні)."""
    cs = 16
    if kind == "wide3":
        w, h = 52, 50
    elif kind == "wide":
        w, h = 52, 34
    else:
        w, h = cols * cs + 12, rows * cs + 12
    lay_part.append(f'<rect x="{x}" y="{cy-h/2}" width="{w}" height="{h}" rx="5" fill="#f6f3e6" stroke="#222" stroke-width="2.5"/>')
    if kind == "wide3":
        for bx, by in ((13, -18), (33, -18), (23, 4)):
            lay_part.append(f'<rect x="{x+bx}" y="{cy+by}" width="6" height="15" fill="#c9a227" stroke="#6b5510" stroke-width="1"/>')
        return w
    if kind == "wide":
        for k in range(2):
            lay_part.append(f'<rect x="{x+13+k*20}" y="{cy-10}" width="6" height="20" fill="#c9a227" stroke="#6b5510" stroke-width="1"/>')
        return w
    cells = [(c, r) for r in range(rows) for c in range(cols)]
    if kind == "t":
        cells = [(0, 0), (1, 0), (0.5, 1)]
    for i, (c, r) in enumerate(cells):
        px, py = x + 6 + c * cs + cs / 2, cy - h / 2 + 6 + r * cs + cs / 2
        if n is not None and i >= n:
            lay_part.append(f'<rect x="{px-4}" y="{py-4}" width="8" height="8" fill="none" stroke="#bbb" stroke-width="1"/>')
        elif kind == "m":
            lay_part.append(f'<rect x="{px-2.5}" y="{py-5.5}" width="5" height="11" fill="#c9a227" stroke="#6b5510" stroke-width="1"/>')
        else:
            lay_part.append(f'<rect x="{px-4.5}" y="{py-4.5}" width="9" height="9" fill="#555" stroke="#222" stroke-width="1"/>')
    return w


def pigtail(x1, x2, cy, cols_):
    """Пучок жил від модуля до колодки; порожній список — жили на фото не видно."""
    if not cols_:
        wire([(x1, cy), (x2, cy)], "unk", 3, dashed=True)
        return
    n = len(cols_)
    for k, c in enumerate(cols_):
        y = cy + (k - (n - 1) / 2) * min(9, 52 / max(n - 1, 1))
        wire([(x1, y), (x2, y)], c, 4)


# --- модуль керування C2
QX, QT, QW = 60, CY0 + 112, 230
ROW = 62
QB = QT + 9 * ROW + 26
block(QX, QT, QW, QB - QT, "#16305f", "#0b1b3a", 12)
text(QX + 20, QT + 34, "A0 · МОДУЛЬ", 17, fill="#fff", weight="bold")
text(QX + 20, QT + 56, "KI-MB(ATS)-C2", 17, fill="#fff", weight="bold")
text(QX + 20, QT + 82, "9 колодок, близько 43 місць", 12, fill="#c9d6f2")
text(QX + 20, QT + 100, "+ шлейф на дисплей A1", 12, fill="#c9d6f2")
text(QX + 20, QB - 62, "усередині: два однакові", 12, fill="#c9d6f2")
text(QX + 20, QB - 45, "малі трансформатори,", 12, fill="#c9d6f2")
text(QX + 20, QB - 28, "одне мале реле", 12, fill="#c9d6f2")
C2CON = [
    ("1", "3 широкі ножі (2 + 1), штирі", (2, 2, "wide3"), ["black", "black", "green"], "2 чорні, зелена — від двох трансформаторів", "вимір напруги й струму генератора (за KDE16STA)", "key"),
    ("2", "2 × 2, гніздо", (2, 2, "f"), [], "жили не простежити", "не визначено", None),
    ("3", "2 × 2, штирі, з паперовою биркою", (2, 2, "m"), [], "жили не видно", "не визначено; напис на бирці від руки, не читається", None),
    ("4", "2 контакти, мала", (2, 1, "m"), [], "жили не видно", "пара: вимір струму або аварійна кнопка", None),
    ("5", "3 × 3, штирі", (3, 3, "m"), ["blue", "red", "black", "brown", "red", "black", "green", "red", "black"], "наша ATS I/O — 9 жил: синя, коричнева, зелена, 3 червоні, 3 чорні", "5 чи 8 — не перевірено", "key"),
    ("6", "2 × 3, гніздо", (3, 2, "f"), [], "жили не простежити", "основний джгут генератора (за формою)", None),
    ("7", "3 контакти (2 + 1), гніздо", (2, 2, "t"), [], "жили не видно", "така сама форма, як у колодки 1; не визначено", None),
    ("8", "3 × 3, гніздо", (3, 3, "f"), [], "жили не простежити", "друга колодка 3 × 3: основний джгут або ATS I/O", None),
    ("9", "2 × 2, штирі, окремий пучок", (2, 2, "m"), ["blue", "blue", "black", "black"], "сині й чорні, 4 жили — від малого реле", "контакти реле; куди — не визначено", None),
]
FX = 440
for i, (num, form, (cc, rr, kind), cols_, seen, what, mark) in enumerate(C2CON):
    cy = QT + 44 + i * ROW
    pigtail(QX + QW, FX, cy, cols_)
    fw = conn_face(FX, cy, cc, rr, kind)
    lay_part.append(f'<circle cx="{QX+QW+34}" cy="{cy}" r="14" fill="#fff" stroke="#16305f" stroke-width="2.5"/>')
    text(QX + QW + 34, cy + 5, num, 14, "middle", "#16305f", "bold")
    text(FX + 84, cy - 4, form, 14, weight="bold")
    text(FX + 84, cy + 15, f"{seen} → {what}", 13, fill="#b00020" if mark else "#444", weight="bold" if mark else "normal")
# --- дисплей: окрема колодка на 2 контакти (видно на відео, задній бік дисплея)
DBT = QB + 16
block(QX, DBT, QW, 66, "#16305f", "#0b1b3a", 12)
text(QX + 20, DBT + 28, "A1 · ДИСПЛЕЙ", 15, fill="#fff", weight="bold")
text(QX + 20, DBT + 48, "KI-MB(ATS)-D2-1", 13, fill="#c9d6f2")
pigtail(QX + QW, FX, DBT + 33, ["red", "black"])
conn_face(FX, DBT + 33, 2, 1, "m")
lay_part.append(f'<circle cx="{QX+QW+34}" cy="{DBT+33}" r="14" fill="#fff" stroke="#16305f" stroke-width="2.5"/>')
text(QX + QW + 34, DBT + 38, "D", 14, "middle", "#16305f", "bold")
text(FX + 84, DBT + 29, "2 контакти — окрема колодка на самому дисплеї", 14, weight="bold")
text(FX + 84, DBT + 48, "червона + чорна → Start Signal Input (контакт 3 ключа) і корпус", 13, fill="#b00020", weight="bold")
text(QX, DBT + 96, "Кольори показано лише там, де жили простежуються до колодки: 1, 9 і дисплей. Колодка 3 × 3 — за записом власника про наш генератор (9 жил).", 13, fill="#666")
text(QX, DBT + 116, "За схемою KDE16STA у модуля з дисплеєм 16 ліній — трьох колодок на 9 + 9 + 6 місць для них вистачає; решта — АВР.", 13, fill="#666")
text(QX, DBT + 144, "Кольори, що збігаються зі схемою KDE11000E/EA: дві фіолетові — аварійна кнопка (Purple 20# × 2); одна помаранчева — ON від ключа (Orange 18#);", 13, fill="#1e8a4c")
text(QX, DBT + 164, "одна біла (є в одному з двох екземплярів) — +12 В (White 18#). Сині на схемі — шина ON після аварійної кнопки (Blue 18#, Blue 20#): електромагніт палива, реле K1.", 13, fill="#1e8a4c")
text(QX, DBT + 184, "Палітра джгута на всіх фото — чорні, коричневі, червоні, зелені, сині: та сама, що в нашій колодці 3 × 3. Кольори колодок 2, 5, 6, 8, намальовані тут раніше, були помилкою розпізнавання.", 13, fill="#666")

# --- блок АВР S2
SX, ST_, SW = 1300, CY0 + 112, 270
SROW = 104
SB_ = ST_ + 4 * SROW + 70
block(SX, ST_, SW, SB_ - ST_, "#5b3f8c", "#2f1d52", 12)
text(SX + 20, ST_ + 32, "БЛОК АВР", 17, fill="#fff", weight="bold")
text(SX + 20, ST_ + 54, "KI-MB-ATS-S2", 17, fill="#fff", weight="bold")
text(SX + 20, ST_ + 76, "4 колодки, 16–17 жил на 18 місць", 12, fill="#d9cdf0")
S2CON = [
    ("слабкострумова частина", "2 × 2 · штирі чи гніздо — не видно", (2, 2, "m", None), ["grey", "grey", "black", "red"], "2 сірі, чорна, червона",
     "Controlling signal — зв'язок із модулем C2", False),
    ("радіатор, випрямляч", "2 × 3, штирі", (3, 2, "m", 5), ["black", "red", "red", "green", "blue"], "чорна, 2 червоні, зелена, синя (5–6 жил)",
     "зарядка АКБ: DC charging output і AC charging input ~15 В", False),
    ("трансформатор", "2 × 2, штирі, три контакти", (2, 2, "m", 3), ["blue", "blue", "red"], "2 сині, червона",
     "вхід 230 В: Citizen AC input або Generator AC signal", False),
    ("два реле й запобіжник", "2 × 2 · штирі чи гніздо — не видно", (2, 2, "f", None), ["green", "green", "grey", "grey"], "2 зелені, 2 сірі",
     "котушки KM1 і KM2: Citizen / Generator supplying output", True),
]
SFX = SX + SW + 170
for i, (zone, form, (cc, rr, kind, nn), cols_, seen, what, sure) in enumerate(S2CON):
    cy = ST_ + 110 + i * SROW
    pigtail(SX + SW, SFX, cy, cols_)
    conn_face(SFX, cy, cc, rr, kind, nn)
    text(SX + SW - 16, cy - 2, "на платі:", 11, "end", "#d9cdf0")
    text(SX + SW - 16, cy + 15, zone, 13, "end", "#fff", "bold")
    text(SFX + 84, cy - 22, form, 14, weight="bold")
    text(SFX + 84, cy - 3, seen, 13, fill="#444")
    text(SFX + 84, cy + 17, "→ " + what, 13, fill="#5b3f8c", weight="bold")
    text(SFX + 84, cy + 35, "найпевніше: дві пари біля двох реле" if sure else "за місцем на платі", 12, fill="#1e8a4c" if sure else "#888")
NX2, NY2 = SX, SB_ + 34
text(NX2, NY2, "Що з цього випливає", 16, weight="bold")
for i, (t_, col) in enumerate([
        ("• За схемою KDE11000E/EA у блока АВР 12 ліній і сигнал керування на панель; якщо сигнал керування — 4 жили, виходить 16. Сходиться.", "#333"),
        ("• У модулі C2 два малі трансформатори, їхні дроти йдуть до колодки 1. За KDE16STA у модуля є вимір напруги й вимір струму генератора — найімовірніше, це вони, а не вхід мережі.", "#333"),
        ("• Запис 2026-12-24: усі 9 сигнальних жил ATS I/O ідуть на одну колодку 3 × 3 плати й мають постійну напругу до корпусу — це низьковольтні лінії. 230 В на жодну з них подавати не можна.", "#b00020"),
        ("• Дисплей має окрему колодку на 2 контакти; за схемою KDE16STA у дисплея рівно дві зовнішні лінії — сигнал «пуск» від ключа й корпус.", "#333"),
        ("• Не перевірено: це фото чужих блоків; контакти, кольори й те, де блок АВР стоїть у KDE12STA, треба звіряти на нашому генераторі.", "#b00020")]):
    text(NX2, NY2 + 26 + i * 22, t_, 13, fill=col)


# ================================================================= ОСНОВНИЙ ПЛАН: два реле біля ключа, оптронне керування з будинку
KY = 3770
lay_part.append(f'<path d="M 40 {KY} H {W-40}" stroke="#ccc" stroke-width="2" stroke-dasharray="6 6"/>')
text(40, KY + 44, "Основний план: два реле біля ключа, керування з будинку через оптрони", 22, weight="bold")
text(40, KY + 70, "Реле замикають контакти ключа на місці: K1 «запалювання» — 1–2, K2 «пуск» — 2–3. По кабелю йде лише струм світлодіодів оптронів; ESP32-C6 стоїть у будинку. Ключ лишається в OFF.", 15, fill="#555")
text(40, KY + 92, "Поки K1 розімкнене, панель знеструмлена й акумулятор не садить. Кольори дротів — зі схеми KDE11000E/EA, на нашому ключі їх треба звірити.", 15, fill="#555")
KON, K1Y, KST, YPW = KY + 170, KY + 250, KY + 450, KY + 545

# --- ключ і два контакти реле
text(70, K1Y - 16, "+ АКБ", 14, weight="bold")
wire([(70, K1Y), (215, K1Y)], "red", 5)
fuse(250, K1Y, "FU1")
wire([(285, K1Y), (612, K1Y)], "white", 5)
dot(340, K1Y); dot(430, K1Y)
text(520, K1Y + 22, "White 18#", 12, "middle", "#555")
lay_part.append(f'<rect x="590" y="{K1Y-30}" width="200" height="60" rx="12" fill="#fff5f5" stroke="#b00020" stroke-width="3"/>')
text(690, K1Y - 40, "КЛЮЧ SA — лишається в OFF", 13, "middle", "#b00020", "bold")
for kx, kyy, nm, lx, ly in ((612, K1Y, "1", 18, 5), (768, K1Y, "2", -18, 5), (690, K1Y + 30, "3", 0, -12)):
    lay_part.append(f'<circle cx="{kx}" cy="{kyy}" r="6.5" fill="#fff" stroke="#b00020" stroke-width="3"/>')
    text(kx + lx, kyy + ly, nm, 14, "middle", weight="bold")
MODX = 1010
wire([(768, K1Y), (MODX, K1Y)], "orange", 5)
dot(870, K1Y); dot(940, K1Y)
text(905, K1Y - 12, "Orange 18#", 12, "middle", "#555")
wire([(430, K1Y), (430, KON), (620, KON)], "white", 5)
wire([(680, KON), (870, KON), (870, K1Y)], "orange", 5)
contact_h(620, 680, KON)
text(650, KON - 26, "K1 «запалювання»", 14, "middle", weight="bold")
text(730, KON - 26, "паралельно 1–2", 12, fill="#555")
wire([(690, K1Y + 30), (690, KST), (MODX, KST)], "pink", 5)
text(800, KST - 12, "Pink 20#", 12, "middle", "#555")
wire([(940, K1Y), (940, K1Y + 80)], "orange", 5)
wire([(940, K1Y + 130), (940, KST)], "pink", 5)
contact_v(940, K1Y + 80, K1Y + 130)
dot(940, KST)
text(918, K1Y + 100, "K2 «пуск»", 14, "end", weight="bold")
text(918, K1Y + 118, "між 2 і 3", 12, "end", "#555")
block(MODX, KY + 205, 220, 295, "#16305f", "#0b1b3a", 12)
for py, nm, sub in ((K1Y, "ON / +12 В", "вхід модуля A0"), (KST, "Start Signal Input", "дисплей A1, колодка D")):
    lay_part.append(f'<circle cx="{MODX}" cy="{py}" r="7" fill="#e7c65a" stroke="#7a6212" stroke-width="1.5"/>')
    text(MODX + 18, py + 5, nm, 14, fill="#fff", weight="bold")
    text(MODX + 18, py + 23, sub, 12, fill="#c9d6f2")
text(MODX + 18, KY + 340, "KI-MB(ATS)-C2 + D2-1", 13, fill="#c9d6f2")
text(MODX + 18, KY + 358, "підігрів і стартер", 12, fill="#c9d6f2")
text(MODX + 18, KY + 375, "вмикає сам модуль", 12, fill="#c9d6f2")

# --- біля ключа: модуль реле й плата оптронів PC817
RBX, RBT, RBW, RBB = 1290, KY + 130, 130, KY + 335
PCX, PCW = 1440, 120
YP1, YP2, YP3 = KY + 232, KY + 292, KY + 405
text((RBX + PCX + PCW) / 2, RBT - 10, "БІЛЯ КЛЮЧА", 13, "middle", "#7a4a12", "bold")
block(RBX, RBT, RBW, RBB - RBT, "#7a4a12", "#3d2508", 12)
text(RBX + 12, RBT + 28, "РЕЛЕ × 8", 14, fill="#fff", weight="bold")
text(RBX + 12, RBT + 47, "модуль 5 В", 12, fill="#f1dfc4")
text(RBX + 12, RBT + 63, "з оптронами", 12, fill="#f1dfc4")
text(RBX + 12, RBB - 14, "3–8 — вільні", 12, fill="#f1dfc4")
text(RBX + 12, YP1 + 5, "K1", 13, fill="#fff", weight="bold")
text(RBX + 12, YP2 + 5, "K2", 13, fill="#fff", weight="bold")
block(PCX, RBT, PCW, RBB - RBT, "#5b3a8c", "#2e1b4d", 12)
text(PCX + 12, RBT + 28, "PC817 × 4", 14, fill="#fff", weight="bold")
text(PCX + 12, RBT + 47, "плата оптронів", 12, fill="#e3d7f5")
text(PCX + 12, RBT + 63, "вхід 3,6–24 В", 12, fill="#e3d7f5")
text(PCX + 12, RBB - 14, "3, 4 — вільні", 12, fill="#e3d7f5")
for py, nm in ((YP1, "канал 1"), (YP2, "канал 2")):
    wire([(RBX + RBW, py), (PCX, py)], "unk", 3)
    lay_part.append(f'<circle cx="{PCX+PCW}" cy="{py}" r="7" fill="#e7c65a" stroke="#7a6212" stroke-width="1.5"/>')
    text(PCX + PCW - 16, py + 5, nm, 13, "end", "#fff", "bold")
wire([(340, K1Y), (340, YPW), (485, YPW)], "white", 4)
fuse(520, YPW, "F · 1–2 А")
wire([(555, YPW), (700, YPW)], "white", 4)
contact_h(700, 760, YPW, closed=True)
text(730, YPW - 18, "S1 — блокування на час обслуговування", 13, "middle", "#b00020", "bold")
wire([(760, YPW), (1330, YPW), (1330, KY + 371)], "white", 4)
wire([(1330, KY + 345), (1330, RBB)], "red", 4)
lay_part.append(f'<rect x="1292" y="{KY+345}" width="76" height="26" rx="5" fill="#fff" stroke="#222" stroke-width="2"/>')
text(1330, KY + 363, "12 → 5 В", 12, "middle", weight="bold")
text(1070, YPW - 12, "живлення плат біля ключа: +12 В від акумулятора", 12, "middle", "#555")
wire([(RBX, KY + 300), (1268, KY + 300)], "yg", 4)
ground(1268, KY + 300)
# монітор АКБ (опція)
lay_part.append(f'<rect x="1400" y="{YP3-32}" width="160" height="64" rx="10" fill="#fff" stroke="#888" stroke-width="2" stroke-dasharray="8 6"/>')
text(1480, YP3 - 8, "монітор АКБ", 13, "middle", weight="bold")
text(1480, YP3 + 10, "опція · 2 × 100 кОм", 12, "middle", "#555")
wire([(1330, YP3), (1400, YP3)], "white", 3, dashed=True)
dot(1330, YP3, 5)

# --- кабель: вита пара
CBX1, CBX2 = 1580, 1740
lay_wire.insert(0, f'<rect x="{CBX1}" y="{KY+110}" width="{CBX2-CBX1}" height="348" rx="14" fill="#f1f1f1" stroke="#999" stroke-width="2" stroke-dasharray="8 6"/>')
text((CBX1 + CBX2) / 2, KY + 136, "КАБЕЛЬ", 14, "middle", "#555", "bold")
text((CBX1 + CBX2) / 2, KY + 154, "вита пара", 13, "middle", "#555")
HX1, HX2 = 1760, 2060
lay_wire.insert(0, f'<rect x="{HX1}" y="{KY+104}" width="{HX2-HX1}" height="390" rx="14" fill="#fff" stroke="#1f6f43" stroke-width="2" stroke-dasharray="8 6"/>')
text(HX2 - 16, KY + 482, "У БУДИНКУ", 14, "end", "#1f6f43", "bold")
text(HX1 + 14, KY + 482, "+12 В — домашній блок", 12, fill="#555")
EX = 1850
for py, nm, opt in ((YP1, "пара 1 — K1", False), (YP2, "пара 2 — K2", False), (YP3, "пара 3 — АКБ (опція)", True)):
    for dy in (-5, 5):
        wire([(PCX + PCW, py + dy), (EX, py + dy)], "unk", 2, dashed=opt)
    text((CBX1 + CBX2) / 2, py - 14, nm, 12, "middle", "#555" if opt else "#111", "normal" if opt else "bold")
    if not opt:
        lay_part.append(f'<rect x="1788" y="{py-13}" width="38" height="16" rx="3" fill="#e9e9e9" stroke="#222" stroke-width="2"/>')
        text(1807, py - 19, "ключ+R", 11, "middle", "#333", "bold")
block(EX, KY + 160, 195, 300, "#1f6f43", "#0e3b23", 12)
text(EX + 97, KY + 192, "ESP32-C6", 18, "middle", "#fff", "bold")
text(EX + 97, KY + 211, "Home Assistant", 12, "middle", "#cdebd8")
text(EX + 14, YP1 + 5, "вихід K1", 13, fill="#fff", weight="bold")
text(EX + 14, YP2 + 5, "вихід K2", 13, fill="#fff", weight="bold")
text(EX + 14, KY + 332, "вхід: генератор працює", 12, fill="#fff", weight="bold")
text(EX + 14, KY + 348, "(GEN-порт Deye, з HA)", 11, fill="#cdebd8")
text(EX + 14, YP3 + 5, "АЦП: напруга АКБ", 12, fill="#fff", weight="bold")
text(EX + 14, YP3 + 21, "(опція)", 11, fill="#cdebd8")
text(EX + 14, KY + 448, "логіка пуску — в платі", 11, fill="#cdebd8")

# --- послідовність
SQX = 2090
text(SQX, KY + 150, "Послідовність", 16, weight="bold")
for i, t_ in enumerate(["1. Команда «пуск» (HA або G-start Deye):",
                        "    замкнути K1.",
                        "2. Зачекати 3–5 с — панель увімкнулась.",
                        "3. Замкнути K2, доки не з'явиться",
                        "    напруга генератора, але не довше",
                        "    5–10 с.",
                        "4. Не завівся — пауза 30 с; до 3 спроб,",
                        "    далі аварія в HA.",
                        "5. Двигун працює — K2 не вмикати.",
                        "6. Зупинка: зняти навантаження,",
                        "    1–2 хв холостого ходу,",
                        "    розімкнути K1."]):
    text(SQX, KY + 178 + i * 21, t_, 13, fill="#333")
text(SQX, KY + 178 + 12 * 21 + 12, "Тривалості орієнтовні —", 13, fill="#b00020")
text(SQX, KY + 178 + 13 * 21 + 12, "перевірити на генераторі.", 13, fill="#b00020")

# --- примітки
NKY = KY + 600
for i, (t_, col) in enumerate([
        ("• Модуль реле й плата PC817 стоять біля ключа, тож контакти 1–2 і 2–3 замикаються на місці й довжина кабелю на них не впливає. S1 розриває їхнє живлення.", "#333"),
        ("• Реле — на 5 В, тому біля ключа знижувач 12 → 5 В. Він під напругою постійно: узяти з малим струмом спокою й заміряти його (5 мА — це близько 3,6 А·год на місяць).", "#333"),
        ("• PC817 × 4 — лише розв'язка: її вихід — транзистор оптрона, до 50 мА за даташитом, котушку реле напряму він надійно не тягне. Тому після неї — модуль реле (наявний: 8 каналів, 5 В; потрібні два). Канали 3 і 4 вільні.", "#333"),
        ("• Якщо на модулі реле є перемичка JD-VCC (окреме живлення оптронів і котушок), плата PC817 зайва: оптрони модуля можна живити з будинку напряму. Подивитись на самій платі.", "#333"),
        ("• Кабель — вита пара, окрема пара на кожне реле. Вхід плати за описом — 3,6–24 В, вихід ESP — 3,3 В, тож у лінію подається 12 В домашнього блока через ключ (транзистор або мале реле) і захисний резистор. Обрив чи замикання пари — реле розімкнене.", "#333"),
        ("• Монітор АКБ (опція): третя пара через два резистори по 100 кОм біля генератора. Довжина кабелю на точність не впливає, але гальванічної розв'язки тоді вже немає. Можна не робити.", "#333"),
        ("• Фото нашого генератора (2026-12-24): під кришкою з торця доступні блок запобіжників, реле HFV4 (KA1, KA2), контактор підігріву й модуль C2 з усіма колодками; у джгуті модуля є помаранчевий дріт — імовірно, контакт 2 ключа. Контакти 4–5 ключа на схемі KDE11000E/EA нікуди не підключені.", "#333"),
        ("• Перевіряється інший варіант (прототип c6-kipor, 2026-12-24): плата ESP32-C6 у корпусі генератора, керування по Zigbee — тоді кабель до будинку й плата PC817 не потрібні. Вирішує замір зв'язку з корпусу.", "#333"),
        ("• K2 взято від контакту 2: без «запалювання» пуск неможливий. Час прокрутки й лічбу спроб тримає сама плата ESP; після її перезавантаження обидва реле розімкнені.", "#333"),
        ("• Не перевірено: нумерація й кольори дротів на ключі; рівень спрацювання входів модуля реле; на платі PC817 — вхідні резистори, полярність виходу, перемичка (сторінка магазину не відкрилась, дані — з описів такої самої плати в інших продавців); чи досить імпульсу «пуск».", "#b00020")]):
    text(60, NKY + i * 22, t_, 13, fill=col)

# ================================================================= ВІДСІК З ТОРЦЯ ГЕНЕРАТОРА: за фото 2026-12-24
FY = NKY + 10 * 22 + 10
lay_part.append(f'<path d="M 40 {FY} H {W-40}" stroke="#ccc" stroke-width="2" stroke-dasharray="6 6"/>')
text(40, FY + 44, "Відсік з торця генератора: що де стоїть (за фото 2026-12-24)", 22, weight="bold")
text(40, FY + 70, "Вид під кришкою з боку генератора змінного струму. Розташування — як на знімках, не в масштабі; кольори дротів — як їх видно на фото. Відповідники (KA1, FU…) — за збігом зі схемою вгорі, без замірів.", 15, fill="#555")


def mark(cx, cy, n):
    lay_text.append(f'<circle cx="{cx}" cy="{cy}" r="13" fill="#fff" stroke="#7b3fa0" stroke-width="3"/>')
    text(cx, cy + 5, str(n), 14, "middle", "#5b2a7a", "bold")


# стінка відсіку, жовтий кожух праворуч, поріг
lay_wire.append(f'<rect x="60" y="{FY+100}" width="1150" height="470" fill="#dcdee1" stroke="#666" stroke-width="2"/>')
lay_wire.append(f'<rect x="1210" y="{FY+100}" width="70" height="470" fill="#f2c200" stroke="#a88700" stroke-width="2"/>')
lay_wire.append(f'<rect x="60" y="{FY+570}" width="1220" height="26" fill="#8a8d91" stroke="#555" stroke-width="2"/>')
# торець генератора змінного струму
lay_wire.append(f'<circle cx="520" cy="{FY+235}" r="120" fill="#b9bdc2" stroke="#666" stroke-width="3"/>')
lay_wire.append(f'<circle cx="520" cy="{FY+235}" r="40" fill="#8f949a" stroke="#666" stroke-width="2"/>')
text(520, FY + 310, "торець генератора", 12, "middle", "#333")
text(520, FY + 325, "змінного струму", 12, "middle", "#333")

# джгут у гофрі вздовж низу
wire([(126, FY + 500), (126, FY + 545), (1090, FY + 545)], "black", 12)
lay_part.append(f'<circle cx="126" cy="{FY+500}" r="24" fill="#222"/>')
text(175, FY + 531, "джгут у гофрі", 12, fill="#444")

# 6 — контактор підігріву
block(140, FY + 270, 120, 80, "#c0392b", "#6e1c13", 8)
text(200, FY + 305, "KA3", 16, "middle", "#fff", "bold")
text(200, FY + 324, "контактор 100 А", 11, "middle", "#fff")
wire([(170, FY + 270), (170, FY + 240), (120, FY + 240), (120, FY + 490)], "black", 9)
wire([(230, FY + 270), (230, FY + 215), (106, FY + 215), (106, FY + 495)], "black", 9)
wire([(185, FY + 350), (185, FY + 420), (134, FY + 420), (134, FY + 485)], "blue", 4)
wire([(215, FY + 350), (215, FY + 440), (146, FY + 440), (146, FY + 490)], "yg", 4)
text(246, FY + 205, "два товсті", 12, fill="#444"); text(246, FY + 220, "чорні кабелі", 12, fill="#444")
text(232, FY + 388, "котушка: синій", 12, fill="#444"); text(232, FY + 403, "і жовто-зелений", 12, fill="#444")
mark(200, FY + 252, 6)

# 5 — блок ножових запобіжників
block(340, FY + 400, 120, 82, "#efe8cf", "#8c8468", 6)
for fx, fc in ((358, "#d62f2f"), (389, "#f4d21f"), (420, "#f4d21f")):
    lay_part.append(f'<rect x="{fx}" y="{FY+410}" width="22" height="26" rx="3" fill="{fc}" stroke="#222" stroke-width="2"/>')
text(400, FY + 456, "запобіжники", 12, "middle", "#333", "bold")
text(400, FY + 471, "10 А + 20 А", 11, "middle", "#555")
for fx, fc, fw in ((360, "grey", 4), (382, "red", 7), (400, "red", 7), (418, "red", 7), (440, "brown", 6)):
    wire([(fx, FY + 482), (fx, FY + 545)], fc, fw)
mark(400, FY + 378, 5)

# 3, 4 — два реле HFV4
for rx, cols, n in ((540, (("blue", 5), ("green", 4), ("yg", 4), ("grey", 4)), 3),
                    (680, (("purple", 4), ("green", 6), ("red", 6), ("yg", 4)), 4)):
    block(rx, FY + 400, 80, 82, "#2b2b2b", "#000", 6)
    text(rx + 40, FY + 436, "HFV4", 14, "middle", "#fff", "bold")
    text(rx + 40, FY + 454, "12 В · 40/30 А", 10, "middle", "#ddd")
    for i, (c_, w_) in enumerate(cols):
        wire([(rx + 14 + i * 17, FY + 482), (rx + 14 + i * 17, FY + 545)], c_, w_)
    mark(rx + 40, FY + 378, n)

# 8 — невизначена плата й колодки джгута
block(860, FY + 385, 110, 145, "#1c1c1c", "#000", 6)
text(915, FY + 440, "плата", 13, "middle", "#fff", "bold")
text(915, FY + 458, "«DB28…»", 13, "middle", "#fff", "bold")
text(915, FY + 478, "не визначено", 11, "middle", "#ffb3b3")
mark(915, FY + 363, 8)
for cx_, cy_ in ((850, FY + 288), (985, FY + 322), (985, FY + 420)):
    lay_part.append(f'<rect x="{cx_}" y="{cy_}" width="44" height="32" rx="4" fill="#efe8cf" stroke="#8c8468" stroke-width="2"/>')
text(1007, FY + 472, "колодки", 11, "middle", "#555"); text(1007, FY + 485, "джгута", 11, "middle", "#555")

# 7 — колодка 3 × 3 із джгутом круглого роз'єму
wire([(930, FY + 242), (800, FY + 242), (800, FY + 104)], "#777", 9)
text(812, FY + 128, "кабель до круглого", 12, fill="#444"); text(812, FY + 143, "роз'єму ATS I/O", 12, fill="#444")
wire([(984, FY + 226), (1100, FY + 226)], "red", 3)
wire([(984, FY + 236), (1100, FY + 236)], "blue", 3)
lay_part.append(f'<rect x="930" y="{FY+215}" width="54" height="54" rx="5" fill="#efe8cf" stroke="#7b3fa0" stroke-width="3"/>')
for r_ in range(3):
    for c_ in range(3):
        lay_part.append(f'<rect x="{937+c_*14}" y="{FY+222+r_*14}" width="11" height="11" fill="#fff" stroke="#555" stroke-width="1.5"/>')
mark(957, FY + 193, 7)

# 1 — модуль керування на правій стінці; 2 — помаранчевий дріт у його джгуті
block(1100, FY + 140, 110, 330, "#16335f", "#0a1c38", 12)
vtext(1162, FY + 320, "A0 · KI-MB(-ATS)-C2", 15, "#fff", "bold")
mark(1155, FY + 165, 1)
for i, c_ in enumerate(("green", "red", "blue", "brown", "purple", "orange")):
    wire([(1100, FY + 256 + i * 18), (1040 + i * 8, FY + 256 + i * 18), (1040 + i * 8, FY + 545)], c_, 5 if c_ == "orange" else 4)
lay_text.append(f'<path d="M 1085 {FY+505} H 1122" stroke="#7b3fa0" stroke-width="2.5"/>')
mark(1136, FY + 505, 2)

text(60, FY + 626, "Усе це доступне з одного відсіку, без розбирання панелі. Лінії сигналу «пуск» (контакт 3 ключа → дисплей) на фото не видно — її ще треба знайти.", 14, fill="#333")

# --- таблиця: номер → що видно → що це на схемі → наскільки певно
TX, TA, TB, TC = 1335, 1372, 1885, 2215
text(TX - 10, FY + 122, "№", 13, fill="#666", weight="bold")
text(TA, FY + 122, "що видно на фото", 13, fill="#666", weight="bold")
text(TB, FY + 122, "що це на схемі вгорі", 13, fill="#666", weight="bold")
text(TC, FY + 122, "наскільки певно", 13, fill="#666", weight="bold")
OKC, WKC, NOC = "#1f7a3d", "#8a6d00", "#b00020"
ROWS = [
    (1, ["модуль на правій стінці, наклейка «KI-MB(-ATS)-C2»; у джгуті зелені,", "червоні, сині, коричневі, фіолетові й один помаранчевий дріт"],
     ["A0 — модуль керування"], ["певно: напис на наклейці"], OKC),
    (2, ["помаранчевий дріт у джгуті модуля"],
     ["імовірно Orange 18#: контакт 2 ключа →", "вхід «ON / +12 В»; тут можна врізати K1"], ["перевірити: +12 В на ньому", "лише з ключем в ON"], WKC),
    (3, ["ліве реле HFV4: синій, зелений, сірий, жовто-зелений"],
     ["KA1 — реле шини ON", "(котушка Blue + корпус)"], ["за кольорами; сірого дроту", "на схемі тут немає"], WKC),
    (4, ["праве реле HFV4: фіолетовий, зелений і червоний (товстіші),", "жовтий (схоже, жовто-зелений)"],
     ["KA2 — реле стартера", "(контакт Red 14# → Green 14#)"], ["за кольорами; котушка за", "схемою сіра, тут фіолетова"], WKC),
    (5, ["блок ножових запобіжників: червоний (10 А) і жовті (20 А);", "знизу три товсті червоні дроти, сірий і коричневий"],
     ["запобіжники з FU1–FU4"], ["який котрий — не встановлено;", "номінали — за кольором корпусу"], WKC),
    (6, ["червоний контактор постійного струму, 100 А: два товсті чорні", "кабелі; котушка — синій і жовто-зелений"],
     ["KA3 — підігрів (свічки)"], ["за виглядом і місцем у колі;", "кабелі не простежено"], WKC),
    (7, ["колодка 3 × 3 із джгутом круглого роз'єму: з боку кабелю", "однотонні жили, далі до плати — червоні, сині"],
     ["роз'єм ATS I/O: 9 сигнальних", "ліній плати керування"], ["збігається з записом", "власника про колодку"], OKC),
    (8, ["плата у відкритому чорному корпусі під модулем,", "наклейка починається з «DB28…»"],
     ["не визначено"], ["—"], NOC),
]
for i, (n, a_, b_, c_, col) in enumerate(ROWS):
    y = FY + 160 + i * 58
    lay_part.append(f'<path d="M {TX-24} {y-22} H {W-40}" stroke="#e3e3e3" stroke-width="1.5"/>')
    mark(TX, y + 3, n)
    for j, t_ in enumerate(a_):
        text(TA, y + j * 17, t_, 13, fill="#222")
    for j, t_ in enumerate(b_):
        text(TB, y + j * 17, t_, 13, fill="#222", weight="bold" if j == 0 else "normal")
    for j, t_ in enumerate(c_):
        text(TC, y + j * 17, t_, 13, fill=col)

# ---------------------------------------------------------------- збирання
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="DejaVu Sans, Arial, sans-serif">',
     '<rect width="100%" height="100%" fill="#fff"/>']
o += lay_wire + lay_part + lay_text + ['</svg>']
open(out, "w", encoding="utf-8").write("\n".join(o))
