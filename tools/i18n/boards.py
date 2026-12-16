"""Traduit les mentions des plateaux (images) : mesure le texte d'origine, l'efface, écrit l'anglais à la même taille."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from engine import MixFont
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'

class SmallCaps:
    """Imitation de Gobold (petites capitales) avec Anton : 1re lettre de chaque mot en grand, le reste en petites capitales."""
    def __init__(self, px, ratio=0.8):
        self.A = ImageFont.truetype(ANTON, px); self.B = ImageFont.truetype(ANTON, int(px * ratio))
    def runs(self, t):
        out = []; start = True
        for ch in t:
            f = self.A if (start and ch.isalpha()) or ch.isdigit() else self.B
            if ch.isalpha(): start = False
            if ch == ' ': start = True
            out.append((f, ch.upper()))
        return out
    def getlength(self, t, d): return sum(d.textlength(c, font=f) for f, c in self.runs(t))
    def draw(self, d, xy, t, fill):
        x, y = xy
        for f, c in self.runs(t): d.text((x, y), c, font=f, fill=fill, anchor='ls'); x += d.textlength(c, font=f)

class Caps:
    def __init__(self, px): self.A = ImageFont.truetype(ANTON, px)
    def getlength(self, t, d): return d.textlength(t.upper(), font=self.A)
    def draw(self, d, xy, t, fill): d.text(xy, t.upper(), font=self.A, fill=fill, anchor='ls')

def mkfont(kind, px):
    return {'lov': MixFont, 'sc': SmallCaps, 'caps': Caps}[kind](px)

def ink(img, box, dark=110):
    a = np.asarray(img.convert('L'))[box[1]:box[3], box[0]:box[2]]
    m = (a < dark).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    H, W = m.shape
    keep = [j for j in range(1, n) if st[j, 3] < H * 0.85 and st[j, 4] >= 3 and st[j, 0] > 0 and st[j, 0] + st[j, 2] < W]
    if not keep: return None
    xs0 = min(st[j, 0] for j in keep); xs1 = max(st[j, 0] + st[j, 2] for j in keep)
    ys0 = min(st[j, 1] for j in keep); ys1 = max(st[j, 1] + st[j, 3] for j in keep)
    return (box[0] + xs0, box[1] + ys0, box[0] + xs1, box[1] + ys1)

def rendered_ink_w(kind, px, text):
    im = Image.new('L', (px * len(text) + 50, px * 3), 255); d = ImageDraw.Draw(im)
    f = mkfont(kind, px); f.draw(d, (10, px * 2), text, 0)
    bb = Image.eval(im, lambda v: 255 - v).getbbox(); return bb[2] - bb[0], bb[3] - bb[1]

def replace(img, box, fr_lines, en_lines, kind, align='left', maxw=None, color=(29, 29, 27)):
    """box : zone contenant uniquement le texte FR (toutes lignes). fr_lines/en_lines : listes de lignes."""
    ib = ink(img, box)
    assert ib, box
    arr = np.asarray(img)
    # fond : médiane des pixels clairs de la zone
    reg = arr[ib[1]:ib[3], ib[0]:ib[2]].reshape(-1, 3)
    lum = reg.mean(axis=1); bg = tuple(int(v) for v in np.median(reg[lum > np.percentile(lum, 60)], axis=0))
    # taille : largeur d'encre de la ligne la plus longue
    longest = max(fr_lines, key=len)
    nl = len(fr_lines); lh = (ib[3] - ib[1]) / nl
    # mesure la largeur réelle de cette ligne (si plusieurs lignes, on prend la plus large bande)
    if nl > 1:
        widths = []
        for i in range(nl):
            sub = ink(img, (box[0], int(ib[1] + i * lh) - 1, box[2], int(ib[1] + (i + 1) * lh) + 1))
            widths.append((sub[2] - sub[0]) if sub else 0)
        w_fr = max(widths); longest = fr_lines[int(np.argmax(widths))]
    else: w_fr = ib[2] - ib[0]
    rw, rh = rendered_ink_w(kind, 100, longest); px = max(6, round(100 * w_fr / rw))
    d = ImageDraw.Draw(img)
    d.rectangle([ib[0] - 3, ib[1] - 3, ib[2] + 3, ib[3] + 3], fill=bg)
    if maxw is None: maxw = (ib[2] - ib[0]) * 1.04
    f = mkfont(kind, px)
    while max(f.getlength(t, d) for t in en_lines) > maxw and px > 6:
        px -= 1; f = mkfont(kind, px)
    # lignes de base d'origine : dernière rangée dense de chaque ligne (on ignore jambages et accents)
    g = np.asarray(Image.fromarray(arr).convert('L'))
    bases = []
    for i in range(nl):
        y0_ = int(ib[1] + i * lh); y1_ = int(ib[1] + (i + 1) * lh) + 1
        rows = (g[y0_:y1_, ib[0]:ib[2]] < 110).sum(axis=1)
        idx = np.nonzero(rows >= 0.3 * rows.max())[0]
        bases.append(y0_ + idx.max() + 1)
    step = (bases[-1] - bases[0]) / (nl - 1) if nl > 1 else lh
    n2 = len(en_lines)
    mid = (bases[0] + bases[-1]) / 2
    for i, t in enumerate(en_lines):
        base = bases[i] if n2 == nl else mid + (i - (n2 - 1) / 2) * step
        w = f.getlength(t, d)
        x = ib[0] if align == 'left' else (ib[0] + ib[2]) / 2 - w / 2
        f.draw(d, (x, base), t, color)
    return img
