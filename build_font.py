"""Adiciona glifos acentuados PT-BR a fonte TMP 'FORCED SQUARE 16x' (resources.assets).
Uso: python build_font.py <pasta _Data> <saida_resources.assets|--preview-only>
"""
import struct, sys, math
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
import UnityPy

DATA = sys.argv[1]
OUT = sys.argv[2]
SLOPE = 21.25           # alpha por px (rampa de -6..+6 px)
GAP = 21                # 1 pixel de jogo entre letra e acento
MARGIN = 14             # halo em volta de cada glifo novo
CELL_GAP = 6

env = UnityPy.load(DATA + '/resources.assets')
mb = tex = mat = None
for o in env.objects:
    if o.type.name == 'MonoBehaviour':
        raw = o.get_raw_data()
        if b'FORCED SQUARE 16x' in raw[:80]:
            mb = (o, raw)
    elif o.type.name == 'Texture2D':
        d = o.read()
        if d.m_Name == 'FORCED SQUARE 16x Atlas':
            tex = (o, d)
    elif o.type.name == 'Material':
        m = o.read()
        if m.m_Name == 'FORCED SQUARE 16x Material':
            mat = (o, m)
assert mb and tex and mat
mbo, raw = mb
n = struct.unpack('<i', raw[176:180])[0]
assert n == 96, n
recs = {}
for k in range(n):
    r = struct.unpack('<i7f', raw[180 + k * 32:212 + k * 32])
    recs[r[0]] = list(r[1:])          # x y w h xo yo adv
glyph_end = 180 + n * 32
assert struct.unpack('<f', raw[140:144])[0] == 1024.0

texo, texd = tex
A = np.array(texd.image)[..., 3].copy()          # topo = linha 0 (orientacao da imagem)
assert A.shape == (1024, 1024)

def tight_mask(gid, drop_top=0):
    x, y, w, h, xo, yo, adv = recs[gid]
    x0, y0 = int(math.floor(x)), int(math.floor(y))
    x1, y1 = int(math.ceil(x + w)), int(math.ceil(y + h))
    m = A[y0:y1, x0:x1] >= 128
    if drop_top:
        m = m[drop_top:]
    ys, xs = np.nonzero(m)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    top_shift = ys.min() + drop_top
    return m, xo, yo - top_shift     # mascara justa, xOffset(esq), top(acima da linha-base)

def sdf_from_mask(m):
    pad = np.pad(m, MARGIN)
    din = edt(pad)
    dout = edt(~pad)
    sd = np.where(pad, din - 0.5, -(dout - 0.5))
    return np.clip(127.5 + SLOPE * sd, 0, 255).astype(np.uint8)

# ---- calibracao: recria 'a' e compara com o original
m, xo, yo = tight_mask(ord('a'))
x, y, w, h = [int(round(v)) for v in recs[ord('a')][:4]]
mine = sdf_from_mask(m)
orig = A[int(math.floor(recs[ord('a')][1])) - 0:int(math.floor(recs[ord('a')][1])) + m.shape[0],
         int(math.floor(recs[ord('a')][0])):int(math.floor(recs[ord('a')][0])) + m.shape[1]]
print('calibracao a: erro medio no interior do retangulo =',
      float(np.abs(mine[MARGIN:-MARGIN, MARGIN:-MARGIN].astype(int) - orig.astype(int)).mean()))

# ---- composicao
ACC = {'acute': ord("'"), 'grave': ord('`'), 'circ': ord('^'), 'tilde': ord('~')}
SPEC = {  # char: (base, acento)
    'á': ('a', 'acute'), 'à': ('a', 'grave'), 'â': ('a', 'circ'), 'ã': ('a', 'tilde'),
    'é': ('e', 'acute'), 'ê': ('e', 'circ'),
    'í': ('i_', 'acute'),
    'ó': ('o', 'acute'), 'ô': ('o', 'circ'), 'õ': ('o', 'tilde'),
    'ú': ('u', 'acute'), 'ü': ('u', 'diaer'),
    'ç': ('c', 'cedil'),
    'Á': ('A', 'acute'), 'À': ('A', 'grave'), 'Â': ('A', 'circ'), 'Ã': ('A', 'tilde'),
    'É': ('E', 'acute'), 'Ê': ('E', 'circ'),
    'Í': ('I', 'acute'),
    'Ó': ('O', 'acute'), 'Ô': ('O', 'circ'), 'Õ': ('O', 'tilde'),
    'Ú': ('U', 'acute'), 'Ü': ('U', 'diaer'),
    'Ç': ('C', 'cedil'),
}

def base_of(name):
    if name == 'i_':                       # i sem ponto: so a haste (4 px de jogo ~ 85.7)
        x, y, w, h, xo, yo, adv = recs[ord('i')]
        return tight_mask(ord('i'), drop_top=int(round(h - 85.7))) + (adv,)
    return tight_mask(ord(name)) + (recs[ord(name)][6],)

def compose(ch):
    bname, acc = SPEC[ch]
    bm, bxo, byo, adv = base_of(bname)
    bh, bw = bm.shape
    items = [(bm, 0, 0)]      # (mask, dx_col, dy_row) relativo ao canto sup-esq da base
    if acc in ACC:
        am, axo, ayo = tight_mask(ACC[acc])
        ah, aw = am.shape
        col = (bw - aw) // 2
        row = -(GAP + ah)
        items.append((am, col, row))
    elif acc == 'cedil':
        dm, _, _ = tight_mask(ord('.'))
        dh, dw = dm.shape
        items.append((dm, (bw - dw) // 2 + 0, bh - 1))   # encosta embaixo (1 px de sobreposicao)
    elif acc == 'diaer':
        dm, _, _ = tight_mask(ord('.'))
        dh, dw = dm.shape
        c1 = max(0, bw // 2 - dw - dw // 2)
        items.append((dm, c1, -(GAP + dh)))
        items.append((dm, c1 + 2 * dw, -(GAP + dh)))
    # bbox
    top = min(r for _, c, r in items)
    left = min(c for _, c, r in items)
    bottom = max(r + mm.shape[0] for mm, c, r in items)
    right = max(c + mm.shape[1] for mm, c, r in items)
    canvas = np.zeros((bottom - top, right - left), bool)
    for mm, c, r in items:
        canvas[r - top:r - top + mm.shape[0], c - left:c - left + mm.shape[1]] |= mm
    new_xo = bxo + left
    new_yo = byo - top               # top < 0 => acima da base
    return canvas, new_xo, new_yo, adv

# ---- empacota na regiao nova (y >= 1024)
new_glyphs = []
cur_x, cur_y, row_h = 10, 1024 + 10, 0
cells = []
for ch in SPEC:
    canvas, xo, yo, adv = compose(ch)
    sd = sdf_from_mask(canvas)
    ch_, cw_ = sd.shape
    if cur_x + cw_ + CELL_GAP > 1024:
        cur_x, cur_y, row_h = 10, cur_y + row_h + CELL_GAP, 0
    cells.append((ch, sd, cur_x, cur_y))
    gx = cur_x + MARGIN
    gy = cur_y + MARGIN
    new_glyphs.append((ord(ch), gx, gy, canvas.shape[1], canvas.shape[0], xo, yo, adv))
    cur_x += cw_ + CELL_GAP
    row_h = max(row_h, ch_)
need_h = cur_y + row_h + 10
H = 2048 if need_h <= 2048 else 3072
print('glifos novos:', len(new_glyphs), 'altura necessaria', need_h, '->', H)

NA = np.zeros((H, 1024), np.uint8)
NA[:1024] = A
for ch, sd, cx, cy in cells:
    NA[cy:cy + sd.shape[0], cx:cx + sd.shape[1]] = np.maximum(NA[cy:cy + sd.shape[0], cx:cx + sd.shape[1]], sd)

# ---- previa: renderiza texto com limiar 50% usando atlas + metricas
allrecs = dict(recs)
for g in new_glyphs:
    allrecs[g[0]] = list(g[1:])
def render(text, scale=0.5, thr=128):
    pen, W = 0, 0
    glyphs = []
    for c in text:
        x, y, w, h, xo, yo, adv = allrecs[ord(c)]
        glyphs.append((c, x, y, w, h, xo, yo, pen)); pen += adv
    W = int(pen) + 40
    base = 240
    img = np.full((340, W), 255, np.uint8)
    for c, x, y, w, h, xo, yo, p in glyphs:
        if c == ' ': continue
        x0, y0, x1, y1 = int(round(x)), int(round(y)), int(round(x + w)), int(round(y + h))
        sub = NA[y0:y1, x0:x1] >= thr
        px, py = int(p + xo) + 20, int(base - yo)
        img[py:py + sub.shape[0], px:px + sub.shape[1]][sub] = 0
    im = Image.fromarray(img)
    return im.resize((int(im.width * scale), int(im.height * scale)), Image.NEAREST)
lines = ['aeiou AEIOU ccc', 'áàâãéêíóôõúç', 'ÁÀÂÃÉÊÍÓÔÕÚÇ', 'não é útil, ação! coração']
ims = [render(t) for t in lines]
sheet = Image.new('L', (max(i.width for i in ims), sum(i.height for i in ims)), 255)
yy = 0
for i in ims:
    sheet.paste(i, (0, yy)); yy += i.height
sheet.save('preview_glifos.png')
Image.fromarray(NA[1024:]).save('atlas_novo_extensao.png')
print('preview_glifos.png gerado')
if OUT == '--preview-only':
    sys.exit(0)

# ---- grava
newrecs = b''.join(struct.pack('<i7f', *g) for g in new_glyphs)
newraw = bytearray(raw[:176] + struct.pack('<i', n + len(new_glyphs)) + raw[180:glyph_end] + newrecs + raw[glyph_end:])
struct.pack_into('<f', newraw, 140, float(H))
mbo.set_raw_data(bytes(newraw))

top_down = NA                                   # linha 0 = topo, mesma convencao de texd.image
rgba = np.zeros((H, 1024, 4), np.uint8); rgba[..., 3] = top_down
texd.m_Height = H
texd.image = Image.fromarray(rgba, 'RGBA')
texd.save()

mo, md = mat
fl = md.m_SavedProperties.m_Floats
for i, (k, v) in enumerate(fl):
    if k == '_TextureHeight':
        fl[i] = (k, float(H))
md.save()

open(OUT, 'wb').write(env.file.save())
print('salvo', OUT)
