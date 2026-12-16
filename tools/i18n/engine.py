"""Moteur de traduction des cartes AMAZONIA.
extract(pdf,page) -> liste de blocs de texte (avec icônes inline numérotées)
render(pdf,page,translations) -> image PIL (170 dpi, page entière) avec le texte remplacé."""
import pymupdf as fitz, re, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

DPI = 170; S = DPI / 72
TITLE_FONT = '/home/claude/tr/fonts/Lovato-merged.ttf'
FALLBACK_FONT = '/usr/share/fonts/truetype/google-fonts/ofl/bitter/Bitter[wght].ttf'
BODY_FONT = '/usr/share/fonts/truetype/google-fonts/ofl/sourcesans3/SourceSans3[wght].ttf'
U = '/mnt/user-data/uploads/'
FORCE_LEFT = False
CLIP = None  # (largeur, hauteur) de la carte en px, centrée dans la page
_docs = {}
def doc(pdf):
    if pdf not in _docs: _docs[pdf] = fitz.open(U + pdf)
    return _docs[pdf]

from fontTools.ttLib import TTFont as _TT
_tt = _TT(TITLE_FONT); _cm = _tt.getBestCmap(); _gl = _tt['glyf']
LOV_OK = {chr(c) for c, gn in _cm.items() if _gl[gn].numberOfContours != 0} | {' '}
class MixFont:
    """Lovato (glyphes dispo) + Bitter Black pour les lettres absentes du sous-ensemble."""
    def __init__(self, px):
        self.a = ImageFont.truetype(TITLE_FONT, px); self.b = ImageFont.truetype(FALLBACK_FONT, int(px * 0.98))
        try: self.b.set_variation_by_axes([900])
        except Exception: pass
        self.size = px
    def runs(self, t):
        out = []
        for ch in t:
            f = self.a if ch in LOV_OK else self.b
            if out and out[-1][0] is f: out[-1][1] += ch
            else: out.append([f, ch])
        return out
    def getlength(self, t, d):
        return sum(d.textlength(r, font=f) for f, r in self.runs(t))
    def draw(self, d, xy, t, fill):
        x, y = xy
        for f, r in self.runs(t):
            d.text((x, y), r, font=f, fill=fill, anchor='ls'); x += d.textlength(r, font=f)

def font(kind, px, bold=False):
    if kind == 'T': return MixFont(px)
    f = ImageFont.truetype(BODY_FONT, px)
    try: f.set_variation_by_axes([700 if bold else 400])
    except Exception: pass
    return f

CODE = re.compile(r'^\s*(?:[A-Z]{1,3}|Obj|Enq|Ev)-\d+\s*$')

def raw_lines(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0: continue
        for l in b['lines']:
            sp = [s for s in l['spans'] if s['text'] != '']
            if not sp: continue
            d = tuple(round(v) for v in l['dir'])
            for s in sp:
                out.append({'bbox': fitz.Rect(s['bbox']), 'text': s['text'], 'font': s['font'], 'size': s['size'], 'color': s['color'], 'dir': d,
                            'bold': 'Bold' in s['font'] or 'Black' in s['font']})
    return out

def extract(pdf, pno):
    page = doc(pdf)[pno]
    spans = raw_lines(page)
    keep = []
    for s in spans:
        if CODE.match(s['text']) and s['size'] < 8: continue
        if not re.search(r'[A-Za-zÀ-ÿ]', s['text']) and not s['text'].isspace():
            # chiffres seuls : en Lovato = dessinés dans une icône (pièce…) -> on n'y touche pas
            if 'Lovato' in s['font'] or s['size'] >= 14: continue
        keep.append(s)
    # regroupe en lignes (même dir, même y)
    keep.sort(key=lambda s: (s['dir'], round((s['bbox'].y0 + s['bbox'].y1) / 2 / 3), s['bbox'].x0 * (1 if s['dir'][0] >= 0 else -1)))
    lines = []
    keep = [s for s in keep if not (s['text'].isspace() and 'Lovato' in s['font'])]
    for s in keep:
        cy = (s['bbox'].y0 + s['bbox'].y1) / 2
        L = lines[-1] if lines else None
        if L and s['text'].isspace() and L['dir'] == s['dir'] and abs(L['cy'] - cy) < 2.5: continue  # espace isolé : ignoré
        if L and L['dir'] == s['dir'] and abs(L['cy'] - cy) < 2.5 and ('Lovato' in L['font']) == ('Lovato' in s['font']) and abs(L['size'] - s['size']) < 1 \
           and (s['bbox'].x0 - L['rect'].x1 < 40 if s['dir'][0] >= 0 else L['rect'].x0 - s['bbox'].x1 < 40):
            L['spans'].append(s); L['rect'] |= s['bbox']
        else:
            lines.append({'spans': [s], 'rect': fitz.Rect(s['bbox']), 'cy': cy, 'dir': s['dir'], 'font': s['font'], 'size': s['size'], 'color': s['color']})
    # regroupe les lignes en blocs
    lines.sort(key=lambda L: (L['dir'], L['cy'] * (1 if L['dir'][0] >= 0 else -1)))
    blocks = []
    def fits(B, L):
        return B['dir'] == L['dir'] and ('Lovato' in B['font']) == ('Lovato' in L['font']) and abs(B['size'] - L['size']) < 1 \
           and abs(L['cy'] - B['lines'][-1]['cy']) < L['size'] * 2.25 and L['rect'].x0 < B['rect'].x1 and L['rect'].x1 > B['rect'].x0 \
           and (L['color'] == B['color'] or 'Lovato' not in L['font'])
    for L in lines:
        B = next((B for B in reversed(blocks) if fits(B, L)), None)
        if B: B['lines'].append(L); B['rect'] |= L['rect']
        else: blocks.append({'lines': [L], 'rect': fitz.Rect(L['rect']), 'dir': L['dir'], 'font': L['font'], 'size': L['size'], 'color': L['color']})
    from collections import Counter
    for B in blocks:
        B['lines'].sort(key=lambda L: L['cy'] * (1 if L['dir'][0] >= 0 else -1))
        B['kind'] = 'T' if 'Lovato' in B['font'] else 'B'
        c = Counter()
        for L in B['lines']:
            for s in L['spans']: c[(s['color'], s['bold'])] += len(s['text'].strip())
        (B['color'], B['bold']) = c.most_common(1)[0][0]
        if B['kind'] == 'T': B['bold'] = False
        others = [k for k in c if k != (B['color'], B['bold'])]
        B['emph'] = others[0] if others else (B['color'], True)
    return blocks

# ---------- géométrie avec rotation 180° ----------
def _flip(r, W, H):  # rect en points -> rect retourné
    return fitz.Rect(W - r.x1, H - r.y1, W - r.x0, H - r.y0)

def block_text(B, icons_per_line):
    parts = []
    for L, ics in zip(B['lines'], icons_per_line):
        items = [(s['bbox'].x0, s['text']) for s in L['spans']] + [(x0, f'[{i}]') for i, x0 in ics]
        items.sort()
        parts.append(''.join(t for _, t in items))
    return re.sub(r'\s+', ' ', ' '.join(parts)).strip()

def find_icons(gray, L, start):
    """Icônes de la ligne L (coordonnées image, ligne droite) : trous entre spans + bouts de ligne."""
    sp = sorted(L['spans'], key=lambda s: s['bbox'].x0)
    y0 = min(s['bbox'].y0 for s in sp); y1 = max(s['bbox'].y1 for s in sp)
    gaps = []
    for a, b in zip(sp, sp[1:]):
        if b['bbox'].x0 - a['bbox'].x1 > 4: gaps.append((a['bbox'].x1, b['bbox'].x0))
    # icône éventuelle juste avant le début ou après la fin de ligne
    h = y1 - y0
    gaps.append((sp[0]['bbox'].x0 - h * 1.5, sp[0]['bbox'].x0)); gaps.append((sp[-1]['bbox'].x1, sp[-1]['bbox'].x1 + h * 1.5))
    out = []
    # couleur du fond du texte : pixels clairs dominants dans les spans de la ligne
    pix = np.concatenate([gray[int(s['bbox'].y0 * S):int(s['bbox'].y1 * S), int(s['bbox'].x0 * S):int(s['bbox'].x1 * S)].ravel() for s in sp])
    bg = float(np.percentile(pix, 85)) if pix.size else 255.0
    for gi, (g0, g1) in enumerate(gaps):
        X0, X1 = max(0, int(g0 * S) - 2), int(g1 * S) + 2
        Y0, Y1 = int((y0 - 1.5) * S), int((y1 + 1.5) * S)
        reg = gray[Y0:Y1, X0:X1]
        if reg.size == 0: continue
        sub = (np.abs(reg.astype(int) - bg) > 12).astype(np.uint8)
        sub = cv2.morphologyEx(sub, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4, 4)))  # enlève les traits fins (cercles, cadres)
        n, lab, st, _ = cv2.connectedComponentsWithStats(sub, 8)
        if n <= 1: continue
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        x, y, w, hh = st[k, :4]
        if st[k, cv2.CC_STAT_AREA] < 60 or hh < h * S * 0.55 or w > max(hh, 1) * 3: continue
        # vraie taille de l'icône : union des taches (zone plus haute) qui coupent la bande de la ligne
        GY0, GY1 = int((y0 - 7) * S), int((y1 + 7) * S)
        big = (np.abs(gray[GY0:GY1, X0:X1].astype(int) - bg) > 12).astype(np.uint8)
        big = cv2.morphologyEx(big, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4, 4)))
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats(big, 8)
        by0, by1 = Y0 - GY0, Y1 - GY0
        def ov(q):  # recouvrement horizontal avec la tache-graine
            a0, a1 = max(q[0], x), min(q[0] + q[2], x + w); return max(0, a1 - a0) / max(1, q[2])
        boxes = [st2[j, :4] for j in range(1, n2) if st2[j, 4] >= 8 and st2[j, 1] < by1 and st2[j, 1] + st2[j, 3] > by0
                 and st2[j, 1] > 0 and st2[j, 1] + st2[j, 3] < big.shape[0] and ov(st2[j, :4]) >= 0.5]
        if boxes:
            bx0 = min(q[0] for q in boxes); bx1 = max(q[0] + q[2] for q in boxes)
            bY0 = min(q[1] for q in boxes); bY1 = max(q[1] + q[3] for q in boxes)
            if bY1 - bY0 < h * S * 2.4 and bx1 - bx0 >= w:
                x, y, w, hh = bx0, bY0 - by0, bx1 - bx0, bY1 - bY0
        if gi >= len(gaps) - 2:  # bouts de ligne : l'icône doit toucher la ligne et ne pas toucher le bord extérieur
            if gi == len(gaps) - 2 and (X1 - (X0 + x + w) > 10 or x <= 0): continue
            if gi == len(gaps) - 1 and (x > 10 or x + w >= reg.shape[1]): continue
        out.append((X0 + x, Y0 + y, X0 + x + w, Y0 + y + hh))
    return out

def bgcolor(arr, r):
    x0, y0, x1, y1 = [int(v) for v in r]
    ring = np.concatenate([arr[max(0, y0 - 3):y0, x0:x1].reshape(-1, 3), arr[y1:y1 + 3, x0:x1].reshape(-1, 3)])
    if not len(ring): return (255, 255, 255)
    return tuple(int(v) for v in np.median(ring, axis=0))

def analyse_img(img, blocks):
    """Pour chaque bloc droit (dir (1,0)) : icônes (crops) et texte FR avec [n]."""
    arr = np.asarray(img); gray = np.asarray(img.convert('L'))
    for B in blocks:
        B['icons'] = []; per = []
        for L in B['lines']:
            ics = find_icons(gray, L, len(B['icons'])) if B['kind'] == 'B' else []
            lst = []
            for r in ics:
                if any(abs(r[0] - q[0]) < 3 and abs(r[1] - q[1]) < 3 for q in B['icons']): continue
                lst.append((len(B['icons']), r[0] / S)); B['icons'].append(r)
            per.append(lst)
        B['fr'] = block_text(B, per)

def cut_icon(img, r):
    c = img.crop(r); a = np.asarray(c.convert('L')).astype(int)
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]))
    m = (np.abs(a - bg) > 12).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        H_ = m.shape[0]
        big_ = 1 + int(np.argmax(st[1:, 4])); bx, by, bw, bh = st[big_, :4]
        def inside(j):
            cxj, cyj = st[j, 0] + st[j, 2] / 2, st[j, 1] + st[j, 3] / 2
            return bx + 0.2 * bw <= cxj <= bx + 0.8 * bw and by + 0.2 * bh <= cyj <= by + 0.8 * bh
        keep = [j for j in range(1, n) if st[j, 4] >= 6 and (j == big_ or inside(j))]
        m = np.isin(lab, keep).astype(np.uint8)
        m = cv2.dilate(m, np.ones((3, 3), np.uint8))
        # remplit les trous (intérieur de l'icône)
        ff = m.copy(); h, w = ff.shape; mask = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, mask, (0, 0), 1)
        holes = (ff == 0); m = (m | holes).astype(np.uint8)
    alpha = Image.fromarray((m * 255).astype(np.uint8)).filter(__import__('PIL.ImageFilter').ImageFilter.GaussianBlur(0.6))
    c = c.convert('RGBA'); c.putalpha(alpha)
    bb = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
    return c.crop(bb) if bb else c

def layout(d, toks, kind, bold, px, maxw, icons, k):
    f = font(kind, px, bold); sp = f.getlength(' ', d) if isinstance(f, MixFont) else d.textlength(' ', font=f)
    fe = font(kind, px, True)
    def tw(t):
        if re.fullmatch(r'\[\d+\]', t): return icons[int(t[1:-1])].width * k
        if t.startswith('\x01'): return d.textlength(t[1:], font=fe) if not isinstance(fe, MixFont) else fe.getlength(t[1:], d)
        return f.getlength(t, d) if isinstance(f, MixFont) else d.textlength(t, font=f)
    tw.fe = fe
    rows = [[]]; w = 0
    for t in toks:
        if t == '\n': rows.append([]); w = 0; continue
        if t.isspace():
            if rows[-1]: rows[-1].append(' '); w += sp
            continue
        ww = tw(t)
        if w + ww > maxw and rows[-1]:
            while rows[-1] and rows[-1][-1] == ' ': rows[-1].pop()
            rows.append([]); w = 0
        rows[-1].append(t); w += ww
    for R in rows:
        while R and R[-1] == ' ': R.pop()
    return f, sp, tw, rows

def balance(d, toks, kind, bold, px, maxw, icons, k):
    """Coupe en autant de lignes que nécessaire, puis équilibre (largeur mini pour le même nb de lignes)."""
    f, sp, tw, rows = layout(d, toks, kind, bold, px, maxw, icons, k)
    n = len(rows); lo = maxw * 0.4; hi = maxw
    for _ in range(12):
        mid = (lo + hi) / 2
        if len(layout(d, toks, kind, bold, px, mid, icons, k)[3]) <= n: hi = mid
        else: lo = mid
    return layout(d, toks, kind, bold, px, hi + 1, icons, k)

def draw_block(img, B, en, W, H):
    d = ImageDraw.Draw(img); arr = np.asarray(img)
    r = B['rect']; R = (r.x0 * S, r.y0 * S, r.x1 * S, r.y1 * S)
    bg = bgcolor(arr, R)
    crops = [cut_icon(img, ic) for ic in B['icons']]
    # icônes externes [P] (Peuple) : prises sur une autre carte (texte 10 pt)
    if '[P]' in (en or ''):
        e = Image.open('/home/claude/tr/ext_peuple.png'); r_ = B['size'] / 10
        crops.append(e.resize((round(e.width * r_), round(e.height * r_)), Image.LANCZOS)); en = en.replace('[P]', f'[{len(crops) - 1}]')
    # effacement : on peint les rectangles sur une copie, puis on ne garde que les taches
    # entièrement contenues dans ces rectangles (texte, icônes) ; cercles et cadres qui en sortent restent intacts
    tc = np.array([(B['color'] >> 16) & 255, (B['color'] >> 8) & 255, B['color'] & 255])
    filled = img.copy(); fd = ImageDraw.Draw(filled)
    U = Image.new('L', img.size, 0); ud = ImageDraw.Draw(U)
    rects = []
    for L in B['lines']:
        for s in L['spans']:
            b = s['bbox']; box = [int(b.x0 * S - 2), int(b.y0 * S - 1), int(b.x1 * S + 2), int(b.y1 * S + 1)]
            px_ = arr[box[1]:box[3], box[0]:box[2]].reshape(-1, 3).astype(int)
            far = px_[np.abs(px_ - tc).max(axis=1) > 90]
            fill = tuple(int(v) for v in np.median(far, axis=0)) if len(far) > 20 else bg
            rects.append((box, fill))
    if rects: bg = tuple(int(v) for v in np.median(np.array([f for _, f in rects]), axis=0))
    for ic in B['icons']: rects.append(([ic[0] - 3, ic[1] - 5, ic[2] + 3, ic[3] + 4], bg))
    IC = Image.new('L', img.size, 0); icd = ImageDraw.Draw(IC)
    for ic in B['icons']: icd.rectangle([ic[0] - 3, ic[1] - 5, ic[2] + 3, ic[3] + 4], fill=255)
    for box, fill in rects: fd.rectangle(box, fill=fill); ud.rectangle(box, fill=255)
    Um = np.asarray(U) > 0
    ys, xs = np.nonzero(Um)
    if len(ys):
        y0_, y1_, x0_, x1_ = max(0, ys.min() - 25), min(img.height, ys.max() + 26), max(0, xs.min() - 25), min(img.width, xs.max() + 26)
        A = arr[y0_:y1_, x0_:x1_].astype(int); Fl = np.asarray(filled)[y0_:y1_, x0_:x1_].astype(int); Uw = Um[y0_:y1_, x0_:x1_]
        ref = np.where(Uw[..., None], Fl, np.array(bg)[None, None, :])
        diff = (np.abs(A - ref).max(axis=2) > 18).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(diff, 8)
        out_cnt = np.bincount(lab[(~Uw) & (diff > 0)].ravel(), minlength=n)
        area = st[:, 4].astype(float)
        # une tache est effacée si elle est (presque) entièrement dans la zone du texte (ombre légère tolérée)
        kill = (out_cnt <= np.maximum(6, 0.2 * area)); kill[0] = False
        erase_c = kill[lab]
        erase = (erase_c & Uw) | (erase_c & ~Uw)
        erase = cv2.dilate(erase.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (Uw | erase_c)
        ICw = np.asarray(IC)[y0_:y1_, x0_:x1_] > 0
        # zones d'icônes : tout ce qui n'appartient pas à un trait qui sort (cercle, cadre) est repeint
        keep_c = (~kill)[lab] & (diff > 0)
        erase |= ICw & ~keep_c
        src = np.where(Uw[..., None], Fl, np.array(bg)[None, None, :])
        A2 = np.where(erase[..., None], src, A).astype(np.uint8)
        img.paste(Image.fromarray(A2), (x0_, y0_))
    d = ImageDraw.Draw(img)
    if not en: return
    arr = np.asarray(img)
    cy = (R[1] + R[3]) / 2; cx = (R[0] + R[2]) / 2
    # largeur dispo : zone de même couleur de fond autour du bloc, plafonnée
    tol = 26
    def extent(yrow):
        row = arr[int(yrow)].astype(int)
        def same(x): return np.abs(row[x] - np.array(bg)).max() <= tol
        l_ = int(R[0]) if same(int(R[0])) else int(cx)
        while l_ > 0 and same(l_ - 1) and R[0] - l_ < 400: l_ -= 1
        r_ = int(R[2]) if same(min(int(R[2]), img.width - 1)) else int(cx)
        while r_ < img.width - 1 and same(r_ + 1) and r_ - R[2] < 400: r_ += 1
        return l_, r_
    cands = [extent(L['cy'] * S) for L in B['lines']] + [extent(cy)]
    l, rr = max(cands, key=lambda t: t[1] - t[0])
    if CLIP:
        cx0 = (img.width - CLIP[0]) / 2 + 10 * S; cx1 = (img.width + CLIP[0]) / 2 - 10 * S
        l = max(l, int(cx0)); rr = min(rr, int(cx1))
    pad = 8 * S if B['kind'] == 'B' else 6 * S
    ext = (rr - l) - 2 * pad
    origw = R[2] - R[0]
    maxw = min(max(origw, min(ext, origw * 1.3 + 20 * S)), (rr - l) - pad)
    centre = (l + rr) / 2 if (abs(((l + rr) / 2) - cx) < 25 * S) else cx
    # alignement à gauche : toutes les lignes FR commencent au même x, loin du centre de la zone
    lefts = [L['rect'].x0 * S for L in B['lines']]
    left_al = (abs(((l + rr) / 2) - cx) >= 25 * S) and (max(lefts) - min(lefts) < 3 * S) and (cx > (l + rr) / 2 + 10 * S or len(B['lines']) == 1 and R[0] - l < (rr - R[2]) * 0.5)
    left_x = R[0]
    if FORCE_LEFT: left_al = True
    nl = len(B['lines'])
    gaps_ = sorted(abs(b2['cy'] - b1['cy']) for b1, b2 in zip(B['lines'], B['lines'][1:]))
    lh = (gaps_[len(gaps_) // 2] * S) if nl > 1 else B['size'] * 1.22 * S
    lh = min(lh, B['size'] * 1.45 * S)
    px0 = int(round(B['size'] * S))
    toks = []; em = False
    for t in re.findall(r'\[\d+\]|\n|[^\s\[]+|\s+', en):
        if t.startswith('*') and not t.isspace(): em = True; t = t[1:]
        end = t.endswith('*') or t.rstrip('.,;:!?').endswith('*')
        punct = ''
        if end:
            m_ = re.match(r'^(.*?)\*([.,;:!?]*)$', t)
            if m_: t, punct = m_.group(1), m_.group(2)
            t = t.replace('*', '')
        toks.append(('\x01' + t) if em and t and not t.isspace() else t)
        if punct: toks.append(punct)
        if end: em = False
    px = px0; done = False
    # 1) même nombre de lignes qu'en FR, en réduisant jusqu'à 85 %
    for p in range(px0, int(px0 * 0.9) - 1, -1):
        k = p / px0; f, sp, tw, rows = balance(d, toks, B['kind'], B['bold'], p, maxw, crops, k)
        if len(rows) <= nl: px = p; done = True; break
    # 2) sinon une ligne de plus (taille normale, puis réduite si besoin)
    if not done:
        for p in range(px0, int(px0 * 0.7) - 1, -1):
            k = p / px0; f, sp, tw, rows = balance(d, toks, B['kind'], B['bold'], p, maxw, crops, k)
            if len(rows) <= nl + 1: px = p; break
    # cas titre 1 ligne qui passe en 2 : on réduit plutôt la police si possible
    if B['kind'] == 'T' and nl == 1 and len(rows) > 1:
        p2 = px0
        while p2 > px0 * 0.72:
            k2 = p2 / px0; r2 = layout(d, toks, 'T', False, p2, ext, crops, k2)[3]
            if len(r2) == 1: px = p2; f, sp, tw, rows = layout(d, toks, 'T', False, p2, ext, crops, k2); break
            p2 -= 1
    # un mot seul plus large que la place : on réduit encore
    def rw(rows_, tw_, sp_): return max((sum(tw_(t) if t != ' ' else sp_ for t in R) for R in rows_), default=0)
    lim = min(maxw, ext) if B['kind'] == 'T' else maxw
    while rw(rows, tw, sp) > lim * 1.01 and px > px0 * 0.6:
        px -= 1; k = px / px0; f, sp, tw, rows = layout(d, toks, B['kind'], B['bold'], px, lim, crops, k)
    k = px / px0; LH = lh * k * (1 if len(rows) <= nl else 0.95)
    top = cy - LH * len(rows) / 2
    col = '#%06x' % B['color']
    if isinstance(f, MixFont):  # ligne de base pour centrer comme anchor 'lm'
        bb = d.textbbox((0, 0), 'Hxd', font=f.a, anchor='ls'); asc_off = -(bb[1] + bb[3]) / 2
    else: asc_off = 0
    for i, Rw in enumerate(rows):
        widths = [tw(t) if t != ' ' else sp for t in Rw]; x = (left_x if left_al else centre - sum(widths) / 2); base = top + LH * (i + 0.5)
        x = max(x, l + pad * 0.6); x = min(x, rr - pad * 0.6 - sum(widths)) if sum(widths) < (rr - l - pad * 1.2) else x
        for t, ww in zip(Rw, widths):
            if re.fullmatch(r'\[\d+\]', t):
                c = crops[int(t[1:-1])]; c2 = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
                img.paste(c2, (round(x), round(base - c2.height / 2)), c2)
            elif t.startswith('\x01'):
                ec, eb = B['emph']; d.text((x, base), t[1:], font=tw.fe, fill='#%06x' % ec, anchor='lm')
            elif t != ' ':
                if isinstance(f, MixFont): f.draw(d, (x, base + asc_off), t, col)
                else: d.text((x, base), t, font=f, fill=col, anchor='lm')
            x += ww

def page_image(pdf, pno):
    pm = doc(pdf)[pno].get_pixmap(dpi=DPI); return Image.frombytes('RGB', (pm.width, pm.height), pm.samples)

def process(pdf, pno, tr=None):
    """tr: liste de chaînes EN (une par bloc, None = laisser), ou None pour seulement analyser.
    Renvoie (img, blocks)."""
    page = doc(pdf)[pno]; W, H = page.rect.width, page.rect.height
    img = page_image(pdf, pno); blocks = extract(pdf, pno)
    up = [b for b in blocks if b['dir'][0] >= 0]; down = [b for b in blocks if b['dir'][0] < 0]
    # blocs retournés : on retourne l'image et les coordonnées
    for b in down:
        for L in b['lines']:
            for s in L['spans']: s['bbox'] = _flip(s['bbox'], W, H)
            L['rect'] = _flip(L['rect'], W, H); L['cy'] = H - L['cy']
            L['spans'].sort(key=lambda s: s['bbox'].x0)
        b['rect'] = _flip(b['rect'], W, H)
    analyse_img(img, up)
    if down:
        fl = img.rotate(180); analyse_img(fl, down)
    order = up + down
    if tr is None: return img, order
    for b, en in zip(order, tr):
        if b in up and en is not None: draw_block(img, b, en, W, H)
    if down and any(en is not None for b, en in zip(order, tr) if b in down):
        img = img.rotate(180)
        for b, en in zip(order, tr):
            if b in down and en is not None: draw_block(img, b, en, W, H)
        img = img.rotate(180)
    return img, order
