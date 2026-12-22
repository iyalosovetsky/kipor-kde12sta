# Схема Kipor KDE12E (основа нашого KDE12STA) + роз'єм ATS I/O з припущеннями й замірами.
# Запуск: python3 schema.py schema.svg   (PNG робить render.sh)
import math
import sys

out = sys.argv[1] if len(sys.argv) > 1 else "schema.svg"
W, H = 2500, 1570

# ---------------------------------------------------------------- дані
# Жили подовжувального кабелю в тому порядку, як їх записано влітку:
# «проти годинникової стрілки з боку роз'єму». Початок відліку не записаний.
START = "A"            # ПРИПУЩЕННЯ: перша жила (червона) сидить на контакті A
OUTER = "ABCDEFGHJKLM"  # зовнішнє коло, проти годинникової з боку гнізд вилки
INNER = {"N": 179, "P": 251, "R": 323, "S": 35, "T": 107}  # кути за фото, жил немає

C = dict(red="#d62f2f", black="#3a3a3a", blue="#2456c8", brown="#8b4a2b", grey="#9a9a9a",
         green="#1e8a4c", orange="#f08a24", yellow="#f4d21f", white="#f4f4f4", pink="#f29bbd",
         yg="#2e9e4f", unk="#4a5560")

# ключ, назва, напруга, опір, клас опору, упевненість, припущення (2 рядки)
#   клас: src — джерело, gnd — земля, low — 0…1 Ом, k — кОм, m — МОм, open — обрив
#   упевненість: ok — колір і замір збігаються зі схемою KDE12E; weak — слабке; none — невідомо
WIRES = [
    ("red", "червона", "12,6 В", "", "src", "ok", ("+12 В від АКБ", "на KDE12E червоний = +12 В контролера")),
    ("yg", "жовто-зелена", "0 В", "", "gnd", "ok", ("земля (корпус)", "")),
    ("green", "зелена", "0,3 В", "23 кОм", "k", "none", ("невідомо — добавка АВР", "не «підігрів»: там була б низькоомна котушка реле")),
    ("yellow", "жовта", "1,4 В", "10 МОм", "m", "none", ("невідомо — кандидат на вхід контролю мережі", "не «пуск»: там була б котушка реле K3")),
    ("blue", "синя", "6,9 В", "обрив", "open", "none", ("невідомо — вихід, що «висить»", "можливо, керування контактором шафи АВР")),
    ("white", "біла", "0,9 В", "57 кОм", "k", "weak", ("датчик температури води?", "холодний — розімкнений; або пара з сірою — вхід мережі")),
    ("black", "чорна", "0,9 В", "5 МОм", "m", "none", ("невідомо — кандидат на вхід контролю мережі", "мегаоми типові для прямого вимірювання 230 В")),
    ("grey", "сіра", "0,9 В", "57 кОм", "k", "none", ("невідомо — симетрична з білою", "пара біла + сіра — кандидат на вхід мережі")),
    ("brown", "коричнева", "0,1 В", "0 Ом", "low", "ok", ("датчик тиску масла", "на заглушеному двигуні замкнений на корпус")),
    ("pink", "рожева", "0,1 В", "0 Ом", "low", "weak", ("невідомо — можливо, втягувальне реле стартера", "на KDE12E рожевого немає; у KDE7000T «pink — K3, starter»")),
    ("orange", "помаранчева", "0,1 В", "1 Ом", "low", "ok", ("«Charge» — обмотка зарядного генератора", "близько 1 Ом до корпусу через обмотку")),
    (None, "пропуск", "", "", "none", "none", ("жили немає", "")),
]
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

text(40, 44, "Kipor KDE12E — електрична схема (основа нашого KDE12STA) і роз'єм ATS I/O з припущеннями", 24, weight="bold")
text(40, 72, "Ліворуч — схема з посібника (с. 22), кольори дротів як в оригіналі. Праворуч — вилка кабелю ATS I/O: що на якій жилі наміряно і чим це може бути.", 15, fill="#555")

# --- генератор
block(60, 110, 300, 235, "#1c4fa0", "#0d2c5e")
text(210, 138, "Генератор", 17, "middle", "#fff", "bold")
block(85, 170, 80, 150, "#e9eef8", "#0d2c5e", 6)
text(125, 252, "AVR", 18, "middle", "#0d2c5e", "bold")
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
text(400, YL - 12, "червоний 6,0", 12, fill="#555")
text(400, YN - 12, "чорний 6,0", 12, fill="#555")
text(930, YE - 12, "жовто-зелений 6,0", 12, fill="#555")
text(66, 760, "жовто-зелений 0,5", 11, fill="#555", extra='transform="rotate(-90 78 760)"')
# трансформатор струму
lay_part.append(f'<path d="M 700 {YL} a 15 17 0 0 1 30 0 a 15 17 0 0 1 30 0" fill="none" stroke="#222" stroke-width="4"/>')
text(730, YL - 28, "трансформатор струму", 12, "middle", "#333", "bold")
wire([(700, YL + 4), (700, 650), (KX, 650)], "red", 4)
wire([(760, YL + 4), (760, 610), (KX, 610)], "unk", 4)
text(775, 642, "червоний 0,5", 11, fill="#555")
# відводи напруги
wire([(900, YL), (900, 520), (KX, 520)], "red", 4)
wire([(840, YN), (840, 560), (KX, 560)], "black", 4)
dot(900, YL); dot(840, YN)
text(915, 512, "червоний 0,5", 11, fill="#555")
text(915, 552, "чорний 0,5", 11, fill="#555")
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
text(665, YON - 11, "синій 1,0 — шина «ON» (+12 В під час роботи)", 12, fill="#555")
# K1
wire([(250, YE), (250, YON)], "unk", 4); dot(250, YE); dot(250, YON)
coil(250, 540, label="K1")
# захист AVR + K2 з діодом
wire([(400, YE), (400, YON)], "unk", 4); dot(400, YE); dot(400, YON)
contact_v(400, 430, 480)
text(420, 452, "захист AVR", 12, fill="#333")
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
text(580, 572, "пуск", 11, "middle", "#ffe0c9"); text(640, 572, "утрим.", 11, "middle", "#ffe0c9")
# аварійна кнопка в шині ON
contact_h(1010, 1070, YON, closed=True)
text(1040, YON - 26, "аварійна кнопка", 12, "middle", "#333", "bold")
wire([(1070, YON), (KX, YON)], "green", 5)
text(1082, YON + 22, "зелений 1,0", 11, fill="#555")

# --- плюс АКБ, запобіжники, ключ
wire([(150, YKEY), (330, YKEY)], "red", 8)
text(165, YKEY - 12, "червоний 6,0", 12, fill="#555")
wire([(330, YKEY), (330, YPLUS), (855, YPLUS)], "red", 6)
dot(330, YKEY); dot(330, YP12)
wire([(330, YKEY), (365, YKEY)], "red", 5)
fuse(400, YKEY, "FU3 · 5 А")
wire([(435, YKEY), (700, YKEY)], "brown", 5)
text(450, YKEY + 22, "коричневий 1,0", 11, fill="#555")
contact_h(700, 770, YKEY)
text(735, YKEY - 30, "КЛЮЧ", 14, "middle", "#b00020", "bold")
text(735, YKEY + 24, "Power Supply Switch", 11, "middle", "#555")
wire([(770, YKEY), (KX, YKEY)], "grey", 5)
text(860, YKEY - 11, "сірий 1,0", 12, fill="#555")
wire([(330, YP12), (365, YP12)], "red", 5)
fuse(400, YP12, "FU4 · 20 А", ly=47)
wire([(435, YP12), (KX, YP12)], "red", 5)
text(650, YP12 - 11, "червоний 1,5", 12, fill="#555")

# --- підігрів
wire([(150, YKEY), (150, 1090)], "red", 8)
fuse(150, 890, "", vertical=True)
text(168, 886, "FU1", 12, fill="#333", weight="bold"); text(168, 902, "50 А", 12, fill="#333", weight="bold")
block(100, 1068, 180, 84, "none", "#666", 8, dashed=True)
text(244, 1060, "реле підігр.", 11, fill="#333", weight="bold")
contact_v(150, 1090, 1132)
wire([(150, 1132), (150, 1215)], "red", 8)
block(105, 1215, 90, 100, "#7a1f6b", "#3d0f36")
text(150, 1260, "свічки", 13, "middle", "#fff", "bold"); text(150, 1280, "підігріву", 13, "middle", "#fff", "bold")
wire([(150, 1315), (150, YG)], "yg", 5)
wire([(KX, YPRE), (235, YPRE), (235, 1082)], "green", 4)
coil(235, 1110, 40, 46)
wire([(235, 1133), (235, YG)], "yg", 4)
text(650, YPRE - 10, "зелений 0,5", 12, fill="#555")

# --- зарядка
block(250, 1180, 100, 140, "#1c4fa0", "#0d2c5e")
text(300, 1238, "зарядний", 13, "middle", "#fff", "bold"); text(300, 1256, "генератор", 13, "middle", "#fff", "bold")
text(300, 1276, "(маховик)", 11, "middle", "#b9c8e6")
wire([(350, 1210), (440, 1210)], "unk", 4); wire([(350, 1295), (440, 1295)], "unk", 4)
wire([(KX, YCH), (400, YCH), (400, 1210)], "orange", 4); dot(400, 1210, 6)
wire([(KX, YCH2), (372, YCH2), (372, 1295)], "unk", 4); dot(372, 1295, 6)
text(650, YCH - 10, "помаранчевий 0,5", 12, fill="#555")
text(650, YCH2 - 10, "без підпису на оригіналі", 12, fill="#888")
block(440, 1185, 60, 140, "#2c6e49", "#143824")
vtext(475, 1255, "регулятор", 13, "#fff", "bold")
wire([(470, YPLUS), (470, 1185)], "red", 5); dot(470, YPLUS)
fuse(470, 1095, "", vertical=True)
text(490, 1099, "FU2 · 20 А", 12, fill="#333", weight="bold")
contact_v(470, 1132, 1172)
text(490, 1158, "контакт K1", 12, fill="#333")
wire([(470, 1325), (470, YG)], "yg", 5)

# --- АКБ
wire([(640, YPLUS), (640, 1200)], "red", 6); dot(640, YPLUS)
lay_part.append('<path d="M 610 1200 h 60 M 624 1216 h 32 M 610 1250 h 60 M 624 1266 h 32" stroke="#222" stroke-width="5" stroke-linecap="round"/>')
wire([(640, 1268), (640, YG)], "yg", 5)
text(598, 1240, "АКБ 12 В", 13, "end", "#333", "bold")
text(486, YPLUS - 11, "червоний 2,5", 12, fill="#555")

# --- стартер
block(715, 1165, 190, 180, "none", "#666", 8, dashed=True)
text(810, 1362, "стартер", 13, "middle", "#333", "bold")
wire([(770, YPLUS), (770, 1195)], "red", 6); dot(770, YPLUS)
contact_v(770, 1195, 1235)
lay_part.append('<path d="M 770 1235 v 14" stroke="#222" stroke-width="4"/><circle cx="770" cy="1277" r="28" fill="#fff" stroke="#222" stroke-width="3"/>')
text(770, 1284, "M", 20, "middle", weight="bold")
wire([(770, 1305), (770, YG)], "yg", 5)
contact_v(855, 1075, 1115)
text(873, 1100, "конт. K3", 12, fill="#333")
wire([(855, YW), (855, 1200)], "white", 6)
wire([(855, YW), (580, YW), (580, 580)], "white", 5)
dot(855, YW)
coil(855, 1222, 40, 44)
text(864, 1264, "втяг.", 11, fill="#333"); text(864, 1278, "реле", 11, fill="#333")
wire([(855, 1244), (855, YG)], "yg", 4)
lay_part.append('<path d="M 835 1222 H 790" stroke="#555" stroke-width="2" stroke-dasharray="5 4"/>')
text(650, YW - 10, "білий 1,5", 12, fill="#555")
text(866, YW + 24, "білий 2,5", 11, fill="#555")

# --- K3, датчики
wire([(KX, YST), (950, YST), (950, 1185)], "yellow", 4)
coil(950, 1213, 46, 52, "K3", side="right")
wire([(950, 1239), (950, YG)], "yg", 4)
text(1010, YST - 10, "жовтий 0,5", 12, fill="#555")
wire([(KX, YWT), (1030, YWT), (1030, 1235)], "white", 4)
contact_v(1030, 1235, 1280)
wire([(1030, 1280), (1030, YG)], "yg", 4)
vtext(1012, 1330, "темп. води", 12, "#333", "bold")
text(1066, YWT - 10, "білий 0,5", 12, fill="#555")
wire([(KX, YOIL), (1100, YOIL), (1100, 1245)], "brown", 4)
contact_v(1100, 1245, 1290, closed=True)
wire([(1100, 1290), (1100, YG)], "yg", 4)
vtext(1082, 1338, "тиск масла", 12, "#333", "bold")
text(1108, YOIL - 10, "корич. 0,5", 11, fill="#555")

# --- шина корпусу
wire([(60, YG), (1150, YG), (1150, 1300), (KX, 1300)], "yg", 6)
for x in (150, 235, 470, 640, 770, 855, 950, 1030, 1100):
    dot(x, YG)
ground(60, YG)
text(700, YG + 24, "корпус (жовто-зелений 0,5)", 12, "middle", "#555")

# --- контролер
block(KX, 470, 220, 870, "#16335f", "#0a1c38", 12)
vtext(1380, 905, "КОНТРОЛЕР ПАНЕЛІ · Digital Panel Controller", 16, "#fff", "bold")
pins = [(520, "напруга L"), (560, "напруга N"), (610, "струм"), (650, "струм"), (YON, "ON · робота"),
        (YKEY, "+12 В з ключа"), (YP12, "+12 В АКБ"), (YPRE, "підігрів"), (YCH2, "заряд (2-й)"),
        (YCH, "заряд Charge"), (YST, "пуск · Start"), (YWT, "темп. води"), (YOIL, "тиск масла"), (1300, "корпус")]
for y, s in pins:
    lay_part.append(f'<circle cx="{KX}" cy="{y}" r="7" fill="#e7c65a" stroke="#7a6212" stroke-width="1.5"/>')
    text(KX + 16, y + 5, s, 13, fill="#fff", weight="bold")
badge(KX + 152, YP12, "red")
badge(KX + 152, YCH, "orange")
badge(KX + 152, YWT, "white")
badge(KX + 152, YOIL, "brown")
badge(KX + 152, 1300, "yg")
badge(700, 1151, "pink")
# аварійний сигнал: 2-й контакт аварійної кнопки ∥ контакт K2
RX = KX + 220
wire([(RX, 540), (1545, 540), (1545, 860), (RX, 860)], "grey", 4)
wire([(RX, 640), (1495, 640), (1495, 800), (RX, 800)], "grey", 4)
wire([(1440, 540), (1440, 640)], "unk", 3); wire([(1495, 540), (1495, 640)], "unk", 3)
contact_v(1440, 565, 615); contact_v(1495, 565, 615)
dot(1440, 540, 5); dot(1495, 540, 5); dot(1440, 640, 5)
text(1410, 528, "Emergency Signal · сірий 0,5", 11, fill="#555")
text(1404, 668, "авар.", 11, fill="#333"); text(1404, 682, "кнопка", 11, fill="#333")
text(1512, 596, "K2", 13, fill="#333", weight="bold")
text(1408, 884, "Overload Signal", 11, fill="#555"); text(1408, 898, "Output", 11, fill="#555")
for y in (540, 640, 800, 860):
    lay_part.append(f'<circle cx="{RX}" cy="{y}" r="7" fill="#e7c65a" stroke="#7a6212" stroke-width="1.5"/>')
# дисплей
block(1440, 980, 100, 280, "#16335f", "#0a1c38", 10)
vtext(1496, 1120, "ДИСПЛЕЙ · Display", 15, "#fff", "bold")
lay_wire.append(f'<path d="M {RX} 1180 H 1440" stroke="#222" stroke-width="16"/>')

# --- примітки під схемою
NY = 1452
text(40, NY, "Чим наш KDE12STA відрізняється від цієї схеми", 16, weight="bold")
notes = ["панель KI-MB(ATS)-D2-1 замість цього контролера: є режими MANUAL / AUTO та індикатори ELE.VOLT, ELE SUPPLY, GEN SUPPLY;",
         "ключ має положення START (тут — лише вимикач живлення, стартер вмикає контролер через K3);",
         "є роз'єм ATS I/O з входом контролю мережі й керуванням контакторами — на схемі KDE12E цього немає взагалі."]
for i, s in enumerate(notes):
    text(54, NY + 26 + i * 22, "• " + s, 14, fill="#333")
text(40, NY + 104, "Тонкі темно-сірі лінії — дроти, колір яких на оригіналі не підписаний. Механічні зв'язки реле не показані: котушка й контакт підписані однаково (K1, K2, K3).", 13, fill="#666")

# ================================================================= ПРАВА ЧАСТИНА: роз'єм ATS I/O
PX = 1640
lay_part.append(f'<path d="M {PX-36} 100 V {H-30}" stroke="#ccc" stroke-width="2" stroke-dasharray="6 6"/>')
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
      ("", "", ""), ("ПРИПУЩЕННЯ про відлік", "bold", "#b00020"),
      (f"червона = {START}, далі за абеткою —", "normal", "#333"), ("проти годинникової з боку гнізд.", "normal", "#333"),
      ("Порядок жил записано, початок — ні:", "normal", "#333"), ("якщо червона не на A, усе коло", "normal", "#333"),
      ("зсувається (START у schema.py).", "normal", "#333")]
for i, (s, wgt, col) in enumerate(ex):
    if s:
        text(EXx, 210 + i * 22, s, 14, fill=col, weight=wgt)
# легенда міток
ly0 = 500
lay_text.append(f'<rect x="{EXx}" y="{ly0-12}" width="58" height="24" rx="12" fill="#fff" stroke="#7b3fa0" stroke-width="2.5"/>')
text(EXx + 29, ly0 + 5, "ATS·J", 13, "middle", "#5b2a7a", "bold")
text(EXx + 70, ly0 + 5, "колір і замір збігаються зі схемою", 13, fill="#333")
lay_text.append(f'<rect x="{EXx}" y="{ly0+22}" width="66" height="24" rx="12" fill="#fff" stroke="#7b3fa0" stroke-width="2.5" stroke-dasharray="5 4"/>')
text(EXx + 33, ly0 + 39, "ATS·F?", 13, "middle", "#5b2a7a", "bold")
text(EXx + 78, ly0 + 39, "слабке припущення", 13, fill="#333")

# таблиця: жила → напруга → опір до корпусу → припущення
TY0, DY = 620, 56
XL, XW1, XW2, XR1, XR2, XRAIL, XT = PX + 22, PX + 50, PX + 250, PX + 250, PX + 360, PX + 410, PX + 440
text(XL - 14, TY0 - 46, "конт.", 12, fill="#666", weight="bold")
text(XW1, TY0 - 46, "жила, напруга до корпусу", 12, fill="#666", weight="bold")
text(XR1 + 55, TY0 - 46, "опір до корпусу", 12, "middle", "#666", "bold")
text(XT, TY0 - 46, "чим це може бути", 12, fill="#666", weight="bold")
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
text(PX, QY + 104, "Розкладка літер — із фото вилки; відповідність «жила → літера» ще треба звірити на розкритій вилці.", 13, fill="#666")

# ---------------------------------------------------------------- збирання
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="DejaVu Sans, Arial, sans-serif">',
     '<rect width="100%" height="100%" fill="#fff"/>']
o += lay_wire + lay_part + lay_text + ['</svg>']
open(out, "w", encoding="utf-8").write("\n".join(o))
