"""Applique l'i18n à index.html :
 - enveloppe les chaînes françaises affichées avec _L (dictionnaire FR→EN),
 - insère le bloc LANG/_L/trV/dictionnaire en tête du script,
 - adapte journal, images, comparaisons de libellés, sélecteur de langue."""
import json, re, sys, subprocess
SRC = sys.argv[1]; DST = sys.argv[2]
h = open(SRC, encoding='utf-8').read()
subprocess.run(['node', '/home/claude/tr/extract_js.js', SRC, '/home/claude/tr/strs_now.json', 'all'], check=True)
strs = json.load(open('/home/claude/tr/strs_now.json'))
ud = json.load(open('/home/claude/tr/ui_dict.json')); D = ud['D']; SKIP = set(ud['skip'])
extra = json.load(open('/home/claude/tr/extra_dict.json'))
FORCE = json.load(open('/home/claude/tr/force.json'))
D.update(FORCE)
# positions JS (UTF-16) -> indices Python
_u16 = []
for i_, ch in enumerate(h):
    _u16.append(i_)
    if ord(ch) > 0xFFFF: _u16.append(i_)
_u16.append(len(h))
for x in strs: x['s'] = _u16[x['s']]; x['e'] = _u16[x['e']]
def line(p): return h.count('\n', 0, p) + 1
a_ = line(h.index('const NAMES = {')); b_ = line(h.index('function PLAYER(s){ return trV'))
skip_lines = set(range(a_, b_ + 1))  # NAMES/ROLE/PLAYER/NAME : traduits à l'affichage (trV)
edits = []
missing = []
for x in strs:
    if x['role'] == 'cmp': continue
    if x['text'] in SKIP: continue
    if not x.get('fr') and x['text'] not in FORCE: continue
    ln = line(x['s'])
    if any(abs(ln - s) == 0 for s in skip_lines): continue
    if x['text'] not in D:
        if x.get('fr'): missing.append((ln, x['text'][:70]))
        continue
    s, e = x['s'], x['e']
    if x['type'] == 'TemplateLiteral': edits.append((s, s, '_L'))
    else: edits.append((s, s, '_L(')); edits.append((e, e, ')'))
for s, e, t in sorted(edits, key=lambda q: q[0], reverse=True):
    h = h[:s] + t + h[e:]
if missing:
    print('NON TRADUITS :', len(missing))
    for m in missing[:40]: print('  ', m)
# ---------- dictionnaire complet ----------
DICT = dict(D); DICT.update(extra['dict'])
block = open('/home/claude/tr/i18n_block.js', encoding='utf-8').read()
block = block.replace('/*DICT*/{}', json.dumps(DICT, ensure_ascii=False)).replace('/*STATIC*/{}', json.dumps(extra['static'], ensure_ascii=False))
anchor = '<script>\n'
i = h.index(anchor, h.index('firebase-database-compat.js')) + len(anchor)
h = h[:i] + block + '\n' + h[i:]
open(DST, 'w', encoding='utf-8').write(h)
print('ok', len(edits), 'insertions')
