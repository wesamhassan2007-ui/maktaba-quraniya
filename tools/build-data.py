#!/usr/bin/env python3
"""يبني ملفات data/ من نسخ OpenShiaLib (مركز القائمية للأبحاث الكمبيوترية، أصفهان — نشر مجاني).
الاستعمال: python3 tools/build-data.py <مجلد OpenShiaLib> <مجلد الإخراج data>
المصادر:
  https://github.com/OpenShiaLib/mafatih-al-jinan        (content/ar/book.json)
  https://github.com/OpenShiaLib/al-sahifa-al-sajjadiya  (content/ar/book.json)
  https://github.com/OpenShiaLib/nahj-al-balagha         (content/ar/book.json)
النصوص تُنقل كما هي، مع تعديلات إملائية آلية فقط: ك/ي الفارسيتان إلى العربيتين، وحذف أرقام الصفحات والفواصل غير المرئية."""
import json, os, re, sys

SRC, OUT = sys.argv[1], sys.argv[2]
AR_LET = "ء-ي"  # نطاق تقريبي للحروف

MAQ = set("على إلى الى حتى متى لدى انى أنى بلى موسى عيسى يحيى مصطفى المصطفى المرتضى المجتبى تعالى الدنيا دنيا الاعلى الأعلى العليا الكبرى الحسنى الاولى الأولى اخرى أخرى الاخرى الأخرى تقوى التقوى هدى الهدى سوى عسى طوبى شتى اولى أولى ذكرى بشرى نجوى مولى المولى رضى ثرى منتهى المنتهى اقصى أقصى ادنى أدنى مستشفى ليلى سلمى قربى القربى يتامى اليتامى نصارى النصارى كسالى سكارى اسرى أسرى فتى الفتى لظى الضحى ضحى طغى سعى رمى هوى الهوى قضى مضى نهى نادى أعطى اعطى اوحى أوحى ابتلى اجتبى اصطفى ارتضى صلى تولى".split())
DIA = "\u064B-\u0652\u0670"

def _yeh(m):
    w = m.group(0)
    core = re.sub("[" + DIA + "]", "", w)
    before = re.sub("[" + "\u0651" + "]", "", w[:-1])  # ignore shadda
    last_mark = re.findall("[" + DIA + "]", w[:-1][-2:] if len(w) > 1 else "")
    prev = w[-2] if len(w) > 1 else ""
    if prev in "\u064E\u0670":   # fatha → ى
        return w[:-1] + "ى"
    if prev == "\u0650":          # kasra → ي
        return w[:-1] + "ي"
    bare = core.replace("ی", "ى")
    b2 = re.sub("^(و|ف|ب|ل)(?=..)", "", bare)
    return w[:-1] + ("ى" if bare in MAQ or b2 in MAQ else "ي")

def fix(t, strip_marks=False):
    t = t.replace("\u200c", "").replace("\u200f", "").replace("\u200e", "").replace("\ufeff", "")
    t = t.replace("ک", "ك").replace("ۀ", "ة")
    # ی في آخر الكلمة: ى أو ي بحسب الحركة قبلها، وإلا فبقائمة الكلمات المعروفة
    t = re.sub("[\u0621-\u06FF" + DIA + "]*ی(?![\u0621-\u06FF])", _yeh, t)
    t = t.replace("ی", "ي")
    if strip_marks:
        t = re.sub("[" + DIA + "]", "", t)
    t = re.sub(r"[ \t]+", " ", t).strip()
    return t

def load(slug):
    with open(os.path.join(SRC, slug, "content/ar/book.json"), encoding="utf-8") as f:
        return json.load(f)["chapters"]

def dump(path, obj):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    return os.path.getsize(p)

PAGE = re.compile(r"^ص\s*\d+$")
STRIP = re.compile(r"[ً-ْٰـّ:،,.()«»\-\s]+")

def meaningful(t):
    b = STRIP.sub(" ", t).strip()
    if b in ("اشارة", "اشاره", ""):
        return False
    if t.rstrip().endswith(":") and len(b.split()) <= 3:
        return False
    return True

def clean_title(t):
    t = fix(t)
    t = re.sub(r"\s*\(\s*", " (", t); t = re.sub(r"\s*\)\s*", ") ", t)
    t = re.sub(r"\s+", " ", t).strip().rstrip(":.،").strip()
    return t

# ---------- مفاتيح الجنان ----------
M = load("mafatih-al-jinan")
CH = {}
for ci in range(10, 42):
    blocks = []
    for x in M[ci]["blocks"]:
        if x["type"] == "h":
            t = clean_title(x["text"])
            if t:
                # العناوين الترقيمية («الثاني :») تبقى داخل النص ولا تظهر في الفهرس
                blocks.append([x["level"], t] if meaningful(x["text"]) else [-x["level"], t])
        elif x["type"] == "p":
            t = fix(x["text"])
            if t and not PAGE.match(t):
                blocks.append([0, t])
    CH[ci] = blocks
# تقسيم الكتاب الإلكتروني يترك أحيانًا فقرات من آخر الفصل في أول الفصل التالي: تُعاد إلى مكانها
for ci in range(41, 10, -1):
    k = 0
    while k < len(CH[ci]) and CH[ci][k][0] == 0:
        k += 1
    CH[ci - 1].extend(CH[ci][:k]); del CH[ci][:k]
idx, total = [], 0
for ci in range(11, 42):
    blocks = CH[ci]
    secs = [[i, b[0], b[1]] for i, b in enumerate(blocks) if b[0] >= 4]
    blocks = [[abs(b[0]), b[1]] for b in blocks]
    title = clean_title(M[ci]["title"])
    total += dump(f"mafatih/{ci}.json", {"t": title, "b": blocks})
    idx.append({"c": ci, "t": title, "s": secs})
total += dump("mafatih/index.json", idx)
print("mafatih", total)

# ---------- الصحيفة السجادية ----------
S = load("al-sahifa-al-sajjadiya")
sah = []
for ci in range(5, 89):
    ch = S[ci]
    paras = []
    for x in ch["blocks"]:
        if x["type"] == "p":
            t = fix(x["text"])
            if t and not PAGE.match(t):
                paras.append(t)
    sah.append({"t": clean_title(ch["title"]), "p": paras})
print("sahifa", dump("sahifa.json", sah), len(sah))

# ---------- نهج البلاغة: الحكم القصيرة والوصايا ----------
N = load("nahj-al-balagha")
hikam = []
num = None
for ci in list(range(333, 376)) + list(range(380, 420)):
    for x in N[ci]["blocks"]:
        if x["type"] == "h":
            m = re.match(r"^(\d+)\s*-", x["text"].strip())
            num = int(m.group(1)) if m else num
        elif x["type"] == "p" and num:
            t = fix(x["text"], True)
            if PAGE.match(t) or t.startswith("باب المختار"):
                continue
            if hikam and hikam[-1][0] == num:
                hikam[-1][1] += " " + t
            else:
                hikam.append([num, t])
def nj(t):
    t = re.sub(r"(^|(?<=\s))و (?=\S)", "و", t)          # واو العطف تُلصق بما بعدها
    t = re.sub(r"(?<=قال)\s+ع\s+", " (عليه السلام): ", t)
    return re.sub(r"\s+ع(?=[\s،]|$)", " (عليه السلام)", t)
hikam = [[n, nj(t)] for n, t in hikam]
short = [h for h in hikam if 25 <= len(h[1]) <= 260]

def letter(start, stop_re):
    out, on, title = [], False, ""
    for ch in N[start:start + 12]:
        for x in ch["blocks"]:
            if x["type"] == "h" and x["level"] == 3:
                if on and re.match(stop_re, x["text"].strip()):
                    return title, out
                if not on:
                    on, title = True, clean_title(x["text"])
                continue
            if not on:
                continue
            t = fix(x.get("text", ""), True)
            if x["type"] == "h":
                if meaningful(t):
                    out.append("## " + clean_title(t))
            elif x["type"] == "p" and t and not PAGE.match(t):
                out.append(t)
    return title, out

w = []
for st, stop in ((292, r"^3[2-9]\s*-"), (308, r"^(4[89]|5\d)\s*-")):
    t, p = letter(st, stop)
    w.append({"t": nj(t), "p": [nj(x) for x in p]})
print("nahj", dump("nahj.json", {"h": short, "w": w}), len(hikam), len(short), [len(x["p"]) for x in w])
