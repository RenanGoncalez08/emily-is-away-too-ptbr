"""Gera orig/<Classe>.txt a partir do TSV produzido por extrair_strings.ps1.
Uso: python gen_orig.py <map_main.tsv>"""
import sys, os, collections
d = collections.OrderedDict()
for l in open(sys.argv[1], encoding='utf-8', newline='\n'):
    t, m, s = l.rstrip('\r\n').split('\t', 2)
    d.setdefault(t.split('+')[0], []).append(s)
os.makedirs('orig', exist_ok=True)
for c, v in d.items():
    open(f'orig/{c}.txt', 'w', encoding='utf-8', newline='').write('\n'.join(v) + '\n')
print(len(d), 'classes em orig/')
