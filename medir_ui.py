"""Mede o quanto os textos de interface (cenas) cresceram em relacao ao original e compara com a largura da caixa.
Uso: python medir_ui.py [--json saida.json]"""
import UnityPy, struct, re, sys, io, os, json, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
BASE = os.path.dirname(os.path.abspath(__file__))
G = 'C:/Users/renan/Desktop/backup-emily-is-away-too/EmilyIsAwayToo_Data/'
BS, NL = chr(92), chr(10)

# avancos dos glifos (px no atlas, fonte de 206) a partir da tabela original; acentuados = avanco da letra base
mb = open(BASE + '/forced_mb.bin', 'rb').read()
n = struct.unpack('<i', mb[176:180])[0]
ADV = {}
for k in range(n):
    r = struct.unpack('<i7f', mb[180 + k * 32:212 + k * 32]); ADV[chr(r[0])] = r[7]
BASEOF = dict(zip('áàâãÁÀÂÃ', 'aaaaAAAA')); BASEOF.update(dict(zip('éêÉÊíÍóôõÓÔÕúüÚÜçÇ', 'eeEEiIoooOOOuuUUcC')))
for ch, b in BASEOF.items(): ADV[ch] = ADV[b]
def width(s, size):
    s = re.sub(r'<[^>]+>', '', s)
    lines = s.split(NL)
    return max(sum(ADV.get(c, ADV['a']) for c in ln) for ln in lines) * size / 206.0, len(lines)

def enc(s):
    b = s.encode('utf-8'); return struct.pack('<i', len(b)) + b + b'\0' * ((4 - len(b) % 4) % 4)

pairs = collections.defaultdict(list)
for l in open(BASE + '/pt/cenas.txt', encoding='utf-8', newline='').read().replace('\r', '').split('\n'):
    if l.strip():
        lv, o, t = l.split('|', 2); pairs[lv].append((o.replace(BS + 'n', NL), t.replace(BS + 'n', NL)))

def rect_width(objs, go_pid, memo={}):
    """largura absoluta estimada da RectTransform do GameObject (None se nao der para resolver)."""
    go = objs[go_pid].read()
    rt = None
    for comp in go.m_Components:
        if comp.path_id in objs and objs[comp.path_id].type.name == 'RectTransform':
            rt = objs[comp.path_id].read()
    if rt is None: return None, None
    ax0, ax1 = rt.m_AnchorMin.x, rt.m_AnchorMax.x
    sd = rt.m_SizeDelta.x
    if abs(ax1 - ax0) < 1e-4: return sd, rt
    father = rt.m_Father.read() if rt.m_Father.path_id else None
    if father is None or father.m_GameObject.path_id == 0: return None, rt
    pw, _ = rect_width(objs, father.m_GameObject.path_id)
    if pw is None: return None, rt
    return (ax1 - ax0) * pw + sd, rt

rows = []
for lv, pr in pairs.items():
    env = UnityPy.load(G + lv)
    objs = {o.path_id: o for o in env.objects}
    for o in env.objects:
        if o.type.name != 'MonoBehaviour': continue
        raw = o.get_raw_data()
        for en, pt in pr:
            needle = enc(en); i = raw.find(needle)
            if i < 0 or i % 4: continue
            after = (i + len(needle) + 0)
            try:
                fs = struct.unpack_from('<f', raw, after + 156)[0]; fs2 = struct.unpack_from('<f', raw, after + 160)[0]
                auto = struct.unpack_from('<i', raw, after + 164)[0]
                fmin = struct.unpack_from('<f', raw, after + 168)[0]; fmax = struct.unpack_from('<f', raw, after + 172)[0]
            except Exception: continue
            if not (4 <= fs <= 200) or fs != fs2: continue
            try: rw, _ = rect_width(objs, struct.unpack_from('<q', raw, 4)[0])
            except Exception as e: rw = None
            go = objs[struct.unpack_from('<q', raw, 4)[0]].read()
            we, le = width(en, fs); wp, lp = width(pt, fs)
            rows.append(dict(level=lv, pid=o.path_id, go=go.m_Name, en=en, pt=pt, size=fs, auto=auto, fmin=fmin, fmax=fmax,
                             w_en=round(we), w_pt=round(wp), ratio=round(wp / we, 2) if we else 0, rect=None if rw is None else round(rw)))
rows.sort(key=lambda r: -r['ratio'])
if '--json' in sys.argv:
    json.dump(rows, open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"{'nivel':6s} {'obj':18s} {'fonte':>5s} {'EN px':>6s} {'PT px':>6s} {'x':>5s} {'caixa':>6s}  texto")
for r in rows:
    flag = ''
    if r['rect'] is not None and r['w_pt'] > r['rect']: flag = 'ESTOURA'
    elif r['ratio'] > 1.2: flag = 'cresceu'
    print(f"{r['level']:6s} {r['go'][:18]:18s} {r['size']:5.0f} {r['w_en']:6d} {r['w_pt']:6d} {r['ratio']:5.2f} {str(r['rect'] if r['rect'] is not None else '?'):>6s}  {flag:8s} {r['en'][:28]!r} -> {r['pt'][:34]!r}")
print(len(rows), 'textos medidos')
