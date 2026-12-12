#!/usr/bin/env python3
"""يبني data/shubbar/<رقم السورة>.json من نسخة تفسير شُبّر الموجودة على GitHub.
الاستعمال: python3 tools/build-shubbar.py tafsir_shubbar.json quran_uthmani.json data/shubbar
المصدر (commit bb5f7db):
  https://github.com/alialrikabi313/anwarsajadia  assets/quran/tafsir_shubbar.json و quran_uthmani.json
النسخة مقسّمة إلى مقاطع (عبارة من الآية + تفسيرها)، وأرقام الآيات فيها مضطربة أحيانًا،
فتُنسب كل عبارة إلى آيتها بمطابقتها مع نص المصحف، وتُقسم المقاطع الطويلة عند أول كلمات الآية التالية.
لا يُكتب أي نص من خارج المصدر؛ التعديل الوحيد حذف أرقام الحواشي مثل ( 1 ).
شكل الملف: {"n":رقم السورة,"a":[...]} لكل آية عنصر:
  نص  = تفسير الآية
  رقم = تفسير هذه الآية مذكور مع تلك الآية
  null = لا يوجد لها تفسير في النسخة"""
import json, re, sys, os, collections

T = json.load(open(sys.argv[1])); Q = json.load(open(sys.argv[2])); OUT = sys.argv[3]
DIAC = re.compile(r'[ؐ-ًؚ-ٟۖ-ۭـ﻿ٰ]')
def skel(w):
    w = DIAC.sub('', w)
    w = re.sub('[ٱأإآاىيئؤوء]', '', w).replace('ة', 'ه')
    return re.sub(r'[^ء-ي]', '', w)
def sk(t): return [x for x in (skel(w) for w in t.split()) if x]
def clean(t): return re.sub(r'\s*\(\s*\d+\s*\)', '', t).strip()

os.makedirs(OUT, exist_ok=True)
st = collections.Counter()
for si, s in enumerate(T):
    n = si + 1; V = Q[str(n)]['verses']; na = len(V)
    stream = []; AS = {}
    for a in range(1, na + 1):
        AS[a] = len(stream)
        for w in sk(V[str(a)]): stream.append((w, a))
    S = [w for w, _ in stream]; AY = [a for _, a in stream]
    OPEN = {b: sk(V[str(b)])[:4] for b in range(1, na + 1)}
    segs = s['ayat']
    def label(v):
        m = re.fullmatch(r'\s*(\d+)(?:-(\d+))?\s*', v or '')
        if not m: return None
        a1 = int(m[1]); a2 = int(m[2] or a1)
        return (a1, a2) if 1 <= a1 <= a2 <= na else None
    def occ(pw, lo, hi):
        L = len(pw)
        return [i for i in range(max(0, lo), min(len(S), hi) - L + 1) if S[i:i + L] == pw]
    def rng(curA, lab):
        lo, hi = curA - 2, curA + 12
        if lab: lo, hi = min(lo, lab[0] - 2), max(hi, lab[1] + 3)
        lo, hi = max(1, lo), min(na, hi)
        return AS[lo], AS[hi] + len(sk(V[str(hi)]))
    def pick(c, curA): return min(c, key=lambda i: (AY[i] < curA, abs(AY[i] - curA)))
    def phrase_match(ph, curA, lab, nxt):
        toks = ph.split(); sks = [skel(t) for t in toks]
        idx = [i for i, x in enumerate(sks) if x]; pw = [sks[i] for i in idx]
        if not pw: return None
        need = min(3, len(pw))
        c = occ(pw[:need], *rng(curA, lab))
        if not c: return None
        i = pick(c, curA); k = 1
        lim = max(AY[i], lab[1] if lab else 0)  # العبارة لا تتجاوز الآيات المذكورة في رقمها
        while (k < len(pw) and i + k < len(S) and S[i + k] == pw[k] and AY[i + k] <= lim
               and not (nxt and S[i + k:i + k + 2] == nxt)): k += 1
        garbage = len(pw) > k + 5  # عبارة مختلطة بنص السورة اللاحق
        if (garbage and i < END[0]) or i < END[0] - 2: return AY[i], ''  # تكرار لما سبق: لا تُعرض
        END[0] = max(END[0], i + k)
        return AY[i], (' '.join(toks[:idx[k - 1] + 1]) if k < len(pw) else ph)
    def quote_anchor(tf, curA, lab):
        for q in re.findall(r'\(([^()]{3,80})\)', tf)[:3]:
            pw = sk(q)
            if len(pw) < 2: continue
            c = occ(pw[:4], *rng(curA, lab))
            if c: return AY[pick(c, curA)]
    def split_inline(text, a):
        parts = []; rest = text
        while True:
            hit = None
            toks = [(m.start(), skel(m.group())) for m in re.finditer(r'\S+', rest)]
            toks = [(p, w) for p, w in toks if w]; W = [w for _, w in toks]
            for b in range(a + 1, min(na, a + 15) + 1):
                k = OPEN[b]
                if len(k) < 3: continue
                for j in range(1, len(W) - len(k) + 1):
                    if W[j:j + len(k)] == k: hit = (b, toks[j][0]); break
                if hit: break
            if not hit: break
            b, pos = hit
            pre = rest[:pos].rstrip()
            if pre.endswith('('): pos = len(pre) - 1  # القوس الذي يفتح الآية التالية يبقى معها
            parts.append((a, rest[:pos].strip())); a = b; rest = rest[pos:]
        parts.append((a, rest.strip()))
        return [(x, t) for x, t in parts if t], a
    def nextp(j):
        for x in segs[j + 1:]:
            p = sk(x['ayah'])
            if p: return p[:2]
    P = collections.defaultdict(list); curA = 1; END = [0]
    for j, seg in enumerate(segs):
        ph = seg['ayah'].strip(); tf = clean(seg['tafsir']); lab = label(seg['verses'])
        if j == 0 and not ph and not seg['verses'].strip(): continue  # مقدمة السورة
        head = ''; a = None
        if ph:
            r = phrase_match(ph, curA, lab, nextp(j))
            if r:
                a, disp = r
                if disp: head = '﴿' + disp + '﴾ '
        if a is None and tf: a = quote_anchor(tf, curA, lab)
        if a is None: a = lab[0] if lab and curA - 1 <= lab[0] <= curA + 15 else curA
        curA = max(1, a)
        if len(tf) > 350: parts, endA = split_inline(tf, curA)
        else: parts, endA = ([(curA, tf)] if tf else []), curA
        if parts: parts[0] = (parts[0][0], head + parts[0][1])
        elif head: parts = [(curA, head.strip())]
        for x, t in parts: P[x].append(t)
        curA = endA
    arr = []
    for a in range(1, na + 1):
        if P.get(a):
            arr.append('\n'.join(P[a])); continue
        arr.append(None)
    # آية بلا تفسير خاص: إن وُجدت كلماتها في تفسير آية قريبة فهي مذكورة معها
    for a in range(1, na + 1):
        if arr[a - 1] is not None: continue
        aw = sk(V[str(a)]); L = 3 if len(aw) >= 3 else len(aw)
        grams = {' '.join(aw[k:k + L]) for k in range(len(aw) - L + 1)}
        found = None
        for b in sorted(range(max(1, a - 15), min(na, a + 5) + 1), key=lambda b: (b > a, abs(b - a))):
            t = arr[b - 1]
            if not isinstance(t, str): continue
            tw = ' ' + ' '.join(sk(t)) + ' '
            if any(' ' + g + ' ' in tw for g in grams): found = b; break
        arr[a - 1] = found
    for x in arr: st['own' if isinstance(x, str) else 'with' if x else 'none'] += 1
    with open(os.path.join(OUT, f'{n}.json'), 'w') as f:
        json.dump({'n': n, 'a': arr}, f, ensure_ascii=False, separators=(',', ':'))
print(dict(st))
