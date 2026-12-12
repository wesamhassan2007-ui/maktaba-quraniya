#!/usr/bin/env python3
"""يبني data/mizan/<رقم السورة>.json: تفسير «مختصر الميزان» للآيات التي لا يوجد لها تفسير في نسخة شُبّر فقط.
الاستعمال: python3 tools/build-mizan.py 12207.automARkdown quran_uthmani.json data
المصدر: مختصر الميزان في تفسير القرآن، العلامة الطباطبائي، تلخيص الياس كلانتري (انتشارات اسوه، طهران ١٣٧٩ش)،
  نسخة مركز القائمية ghbook.ir رقم 12207، منقولة عن أرشيف OpenITI:
  https://github.com/OpenITI/RAW_Ghbook  الملف 12207.automARkdown
خطوات البناء (لا يُكتب أي نص من خارج المصدر):
 1) صفحات النسخة الرقمية متداخلة (مجلّدان أو أكثر مخلوطة)، فتُعاد كل صفحة إلى مكانها بأرقام الصفحات PageV..P..
 2) يُقسم «البيان» إلى مقاطع تبدأ بـ«قوله تعالي: <نص الآية>»، ويُنسب المقطع إلى آيته بمطابقة كلماته مع نص المصحف
    في السورة المذكورة في عنوان القسم. المقطع الذي لا يطابق آية لا يُستعمل.
 3) يُؤخذ فقط ما يخص الآيات التي قيمتها null في data/shubbar.
 4) تصحيح إملائي آلي للحرفين فقط: التاء المربوطة (ه←ة) والألف المقصورة (ي←ى)، لأن النسخة الرقمية فقدتهما.
    الكلمة تُصحَّح إن كانت صيغتها بالتاء/الألف موجودة في نصوص التطبيق الأخرى وصيغتها الحالية غير موجودة،
    أو كانت من قائمة ثابتة (على، إلى، حتى، تعالى…). «علي» قبل «عليه السلام» ونحوها تبقى كما هي.
شكل الملف: {"n":رقم السورة,"u":[[من آية,إلى آية,النص],...],"v":{"رقم الآية":[أرقام المقاطع]}}"""
import json, re, sys, os, glob, collections

SRC, QF, DATA = sys.argv[1], sys.argv[2], sys.argv[3]
Q = json.load(open(QF))
DIAC = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭـ﻿]')
def skel(w):
    w = DIAC.sub('', w); w = re.sub('[ٱأإآاىيئؤوء]', '', w).replace('ة', 'ه')
    return re.sub(r'[^ء-ي]', '', w)
def sk(t): return [x for x in (skel(w) for w in t.split()) if x]

# 1) إعادة ترتيب الصفحات
blocks, cur = [], []
for l in open(SRC).read().split('\n'):
    m = re.match(r'PageV\d+P(\d+):?$', l.strip())
    if m: blocks.append([int(m[1]), cur]); cur = []
    else: cur.append(l)
nb = len(blocks); nxt = [None] * nb; haspred = [False] * nb
for i in range(nb):
    for j in range(i + 1, min(nb, i + 60)):
        if not haspred[j] and blocks[j][0] == blocks[i][0] + 1:
            nxt[i] = j; haspred[j] = True; break
L = []
for i in range(nb):
    if haspred[i]: continue
    k = i
    while k is not None:
        L += blocks[k][1] + ['@PAGE']; k = nxt[k]
L += cur

# 2) الأقسام والفقرات
HRE = re.compile(r'### \|+ \[سوره (.+?) \((\d+)\): (?:الآيات (\d+) الي (\d+)|آيه (\d+))\]')
heads = [i for i, l in enumerate(L) if l.startswith('### ')]
def lev(i): return L[i].split()[1].count('|')
def paras(lines):
    out = []; brk = False
    for l in lines:
        if l == '@PAGE': brk = True; continue
        if not l.strip(): continue
        if l.startswith('~~') and out: out[-1] += ' ' + l[2:].strip()
        elif l.startswith('# '):
            t = l[2:].strip()
            # فقرة قطعها آخر الصفحة تُوصل بما بعدها
            if brk and out and not out[-1].startswith('###') and not re.search(r'[.:؛!؟»)\]]\s*$', out[-1]): out[-1] += ' ' + t
            else: out.append(t)
        elif l.startswith('###'): out.append(l)
        elif out: out[-1] += ' ' + l.strip()
        brk = False
    return out
START = re.compile(r'^(?:و?قوله(?: تعالي)?\s*:)\s*(.*)')
U = collections.defaultdict(list)
for k, i in enumerate(heads):
    m = HRE.match(L[i])
    if not m: continue
    s = int(m[2]); a = int(m[3] or m[5]); b = int(m[4] or m[5])
    j = next((h for h in heads[k + 1:] if lev(h) <= lev(i)), len(L))
    V = Q[str(s)]['verses']; na = len(V)
    lo, hi = max(1, a - 1), min(na, b + 1)
    stream = [(w, v) for v in range(lo, hi + 1) for w in sk(V[str(v)])]
    S = [w for w, _ in stream]; AY = [v for _, v in stream]
    cu = None
    for p in paras(L[i + 1:j]):
        q = p.lstrip('#| ').strip()
        if re.match(r'^(بحث|روايات)', q) and len(q) < 40: break  # البحث الروائي وغيره خارج التفسير
        if p.startswith('###'): continue
        mm = START.match(p)
        if not mm:
            if cu: cu[2].append(p)
            continue
        ph = mm[1]; tailw = None
        t2 = re.match(r'(.*?)\s*-\s*(?:الي|إلي|إلى) قوله\s*-\s*(.*)', ph)
        if t2: ph = t2[1]; tailw = sk(t2[2])[:4]
        pw = sk(ph)[:12]; hit = None; curv = cu[0] if cu else lo; need = 0
        for need in (4, 3, 2):
            if len(pw) < need: continue
            c = [x for x in range(len(S) - need + 1) if S[x:x + need] == pw[:need]]
            if need == 2: c = [x for x in c if AY[x] >= curv and (x == 0 or AY[x - 1] != AY[x])]
            if c: hit = min(c, key=lambda x: (AY[x] < curv, abs(AY[x] - curv))); break
        if hit is None: cu = None; continue
        kk = need
        while kk < len(pw) and hit + kk < len(S) and S[hit + kk] == pw[kk]: kk += 1
        end = AY[hit + kk - 1]
        if kk < len(pw):  # «أول الآية … آخر كلمة من آية لاحقة»
            for v in range(end + 1, min(hi, end + 8) + 1):
                if sk(V[str(v)])[-1] == pw[kk]: end = v; break
        if tailw:
            for x in range(hit, len(S) - len(tailw) + 1):
                if S[x:x + len(tailw)] == tailw: end = max(end, AY[x + len(tailw) - 1]); break
        cu = [AY[hit], end, [p]]
        U[(s, AY[hit])].append(cu)

# 4) التاء المربوطة والألف المقصورة
def toks(t): return re.findall(r'[ء-ي]+', DIAC.sub('', t))
VOC = collections.Counter()
for f in glob.glob(os.path.join(DATA, '**', '*.json'), recursive=True):
    if os.sep + 'mizan' + os.sep not in f: VOC.update(toks(open(f).read()))
FIX = {'تعالي': 'تعالى', 'الي': 'إلى', 'إلي': 'إلى', 'حتي': 'حتى', 'صلي': 'صلى', 'معني': 'معنى', 'المعني': 'المعنى',
       'بمعني': 'بمعنى', 'فالمعني': 'فالمعنى', 'موسي': 'موسى', 'عيسي': 'عيسى', 'انتهي': 'انتهى', 'يري': 'يرى',
       'تري': 'ترى', 'علي': 'على', 'وعلي': 'وعلى', 'فعلي': 'فعلى', 'متي': 'متى', 'لدي': 'لدى', 'سوي': 'سوى',
       'أولي': 'أولى', 'الأولي': 'الأولى', 'أخري': 'أخرى', 'الأخري': 'الأخرى', 'مبني': 'مبنى', 'بلي': 'بلى'}
ALI = re.compile(r'^\s*(عليه السلام|عليهما السلام|بن أبي طالب|بن الحسين|بن موسى|بن موسي|أمير المؤمنين|\(ع\))')
def fix(text):
    def rep(m):
        w = m.group(0)
        if w in FIX:
            if w in ('علي', 'وعلي', 'فعلي') and ALI.match(text[m.end():m.end() + 20]): return w
            return FIX[w]
        if w[-1] in 'هي':
            alt = w[:-1] + ('ة' if w[-1] == 'ه' else 'ى')
            if VOC[alt] and not VOC[w]: return alt
            if not VOC[w] and not VOC[alt] and w.endswith('يه') and w.startswith(('ال', 'وال', 'بال', 'فال', 'لل')): return alt
        return w
    return re.sub(r'[ء-ي]+', rep, text)

# 3) الآيات الناقصة في شُبّر فقط
out = os.path.join(DATA, 'mizan'); os.makedirs(out, exist_ok=True)
st = collections.Counter(); surahs = []
for n in range(1, 115):
    shb = json.load(open(os.path.join(DATA, 'shubbar', f'{n}.json')))['a']
    units = []; vmap = {}
    for v, x in enumerate(shb, 1):
        if x is not None: continue
        ids = []
        cands = [u for u in U.get((n, v), [])] or [u for (s, a), us in U.items() if s == n and a < v for u in us if u[1] >= v]
        for u in cands:
            t = fix('\n'.join(u[2]))
            key = (u[0], u[1], t)
            if key not in units: units.append(key)
            ids.append(units.index(key))
        if ids: vmap[str(v)] = ids; st['own' if U.get((n, v)) else 'with'] += 1
        else: st['none'] += 1
    f = os.path.join(out, f'{n}.json')
    if vmap:
        surahs.append(n)
        with open(f, 'w') as fh: json.dump({'n': n, 'u': [list(k) for k in units], 'v': vmap}, fh, ensure_ascii=False, separators=(',', ':'))
    elif os.path.exists(f): os.remove(f)
print(dict(st)); print('surahs', json.dumps(surahs, separators=(',', ':')))
