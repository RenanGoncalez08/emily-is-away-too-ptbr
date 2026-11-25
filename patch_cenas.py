"""Aplica pt/cenas.txt nos arquivos de cena (level1..4). Uso: python patch_cenas.py <_Data origem> <pasta saida>"""
import UnityPy, struct, sys, os, collections
SRC, OUT = sys.argv[1], sys.argv[2]
BS, NL = chr(92), chr(10)
os.makedirs(OUT, exist_ok=True)
tr = collections.defaultdict(list)
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pt', 'cenas.txt'), encoding='utf-8', newline='').read().replace('\r', '').split('\n'):
    if not l.strip(): continue
    lv, o, t = l.split('|', 2)
    tr[lv].append((o.replace(BS + 'n', NL), t.replace(BS + 'n', NL)))

def pad(n): return (4 - n % 4) % 4
def enc(s):
    b = s.encode('utf-8'); return struct.pack('<i', len(b)) + b + b'\0' * pad(len(b))

for lv, pairs in tr.items():
    env = UnityPy.load(os.path.join(SRC, lv))
    used = collections.Counter(); changed = 0
    for o in env.objects:
        if o.type.name != 'MonoBehaviour': continue
        raw = bytearray(o.get_raw_data()); dirty = False
        for orig, new in pairs:
            needle = enc(orig); start = 0
            while True:
                i = bytes(raw).find(needle, start)
                if i < 0: break
                if i % 4 == 0:
                    raw[i:i + len(needle)] = enc(new); dirty = True; used[orig] += 1; start = i + len(enc(new))
                else:
                    start = i + 1
        if dirty:
            o.set_raw_data(bytes(raw)); changed += 1
    missing = [o for o, _ in pairs if not used[o]]
    print(f'{lv}: {changed} objetos alterados, {sum(used.values())} substituicoes, nao encontradas: {len(missing)}')
    for m in missing: print('   FALTOU:', repr(m[:60]))
    open(os.path.join(OUT, lv), 'wb').write(env.file.save())
