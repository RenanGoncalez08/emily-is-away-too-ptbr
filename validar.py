"""Valida pt/<Classe>.txt contra orig/<Classe>.txt.
Uso: venv\\Scripts\\python.exe validar.py <Classe> [-v]
-v mostra o texto final (apos aplicar os '<' = apagar) das linhas digitadas.
Sai com codigo 1 se houver ERRO (avisos nao falham)."""
import sys, re, io, os, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
BASE = os.path.dirname(os.path.abspath(__file__))
cls = sys.argv[1]
verbose = '-v' in sys.argv

def read_lines(p):
    return open(p, encoding='utf-8', newline='').read().replace('\r', '').split('\n')

orig = read_lines(f'{BASE}/orig/{cls}.txt')
if orig and orig[-1] == '':
    orig.pop()
files = [f'{BASE}/pt/{cls}.txt'] + sorted(glob.glob(f'{BASE}/pt/{cls}.part*.txt'))
pt, errs, warns = {}, [], []
for f in files:
    if not os.path.exists(f):
        continue
    for n, l in enumerate(read_lines(f), 1):
        if not l.strip('\n'):
            continue
        if '|' not in l or not l.split('|', 1)[0].isdigit():
            errs.append(f'{os.path.basename(f)} linha {n}: formato invalido (esperado "idx|texto")'); continue
        i, t = l.split('|', 1); i = int(i); t = t.replace(r'\s', ' ')
        if i in pt: errs.append(f'idx {i} duplicado')
        pt[i] = t

TAG = re.compile(r'</?(?:color|size|link|sprite|b|i|u|s|sup|sub|smallcaps|br|mark|alpha|line-height|cspace|indent|nobr|page|pos|space|style|voffset|width|font|material|gradient|rotate|scale|noparse|align|allcaps|lowercase|uppercase|margin|mspace)\b[^<>]*>|\{\d+(?::[^}]*)?\}')
OK = set(chr(c) for c in range(32, 127)) | set('áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ…')

def backspace(s):
    out, under = [], False
    s = re.sub(r'<3+', lambda m: '' * (len(m.group()) - 1), TAG.sub('', s))  # <3 = coracao, nao apaga
    for ch in s.rstrip('~'):
        if ch == '<':
            if out: out.pop()
            else: under = True
        else:
            out.append(ch)
    return ''.join(out), under

for i, t in sorted(pt.items()):
    if not (1 <= i <= len(orig)):
        errs.append(f'idx {i} fora do intervalo 1..{len(orig)}'); continue
    o = orig[i - 1]
    if o.endswith('~') != t.endswith('~'): errs.append(f'{i}: "~" final diferente | {o!r} -> {t!r}')
    if sorted(TAG.findall(o)) != sorted(TAG.findall(t)): errs.append(f'{i}: tags/{{0}} diferentes | {o!r} -> {t!r}')
    if o.count('\\n') != t.count('\\n'): errs.append(f'{i}: numero de \\n diferente | {o!r} -> {t!r}')
    if o[:1] == ' ' and t[:1] != ' ': errs.append(f'{i}: espaco inicial perdido | {o!r} -> {t!r}')
    if o[-1:] == ' ' and t[-1:] != ' ': errs.append(f'{i}: espaco final perdido | {o!r} -> {t!r}')
    if o[:1] != ' ' and t[:1] == ' ': errs.append(f'{i}: espaco inicial sobrando | {o!r} -> {t!r}')
    if o[-1:] != ' ' and t[-1:] == ' ': errs.append(f'{i}: espaco final sobrando | {o!r} -> {t!r}')
    bad = sorted({c for c in t if c not in OK})
    if bad: errs.append(f'{i}: caractere sem glifo na fonte {bad} | {t!r}')
    fin, under = backspace(t)
    if under: errs.append(f'{i}: mais "<" do que caracteres digitados | {t!r}')
    if not o.strip('~') and t != o: errs.append(f'{i}: linha so de controle foi alterada | {o!r} -> {t!r}')
    if re.fullmatch(r'[0-9A-Fa-f]{6}', o) and t != o: errs.append(f'{i}: codigo de cor alterado')
    if '~' not in o and len(o) <= 30 and len(fin) > 38 and '<' not in o:
        warns.append(f'{i}: possivel opcao longa ({len(fin)} car.) {t!r}')
    if verbose and TAG.sub('', t).count('<'):
        print(f'  {i:4d} {fin!r}   <= {backspace(o)[0]!r}')

for e in errs: print('ERRO ', e)
for w in warns: print('AVISO', w)
print(f'{cls}: {len(orig)} strings originais, {len(pt)} traduzidas, {len(errs)} erros, {len(warns)} avisos')
sys.exit(1 if errs else 0)
