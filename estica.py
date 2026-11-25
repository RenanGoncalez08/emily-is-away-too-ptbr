"""Espelha a marca de voz 'letra final esticada' do original (ex.: chillinn, wayy) nas linhas traduzidas que a perderam.
Uso: estica.py [--aplicar]"""
import glob,os,re,sys,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
APPLY='--aplicar' in sys.argv
def rd(p): return open(p,encoding='utf-8',newline='').read().replace('\r','').split('\n')
# ultima palavra (>=3 letras) + pontuacao/emoticon opcional + '~' opcional
TAIL=re.compile(r'^(.*?)([A-Za-zÀ-ÿ]{3,})([?!.,)\]]*)((?:\s+(?:[:;=]\S+|xD|D:|lol|haha))?)(~?)$')
LEGIT=set('lsfeot')                      # dobras naturais do ingles (all, miss, off, see, too, butt)
def stretched_en(s):
    m=TAIL.match(s)
    if not m or '<' in s[s.rfind(' ')+1:]: return False
    w=m.group(2).lower()
    if re.search(r'(.)\1\1$',w): return True
    return bool(re.search(r'([a-z])\1$',w)) and w[-1] not in LEGIT
def stretched_pt(s):
    m=TAIL.match(s)
    if not m: return False
    w=m.group(2).lower()
    return bool(re.search(r'(.)\1\1',w) or re.search(r'(.)\1$',w) or re.search(r'([^rsc])\1',w))
EXC={'lol','haha','hehe','ahah','xdd','kkk'}
tot=0
for who in ['Emily','Evelyn']:
    for c in [os.path.basename(f)[:-4] for f in sorted(glob.glob(f'orig/Chapter*{who}Script.txt'))]:
        o=rd(f'orig/{c}.txt')[:-1]
        done=0; samples=[]
        for pf in [f'pt/{c}.txt']+sorted(glob.glob(f'pt/{c}.part*.txt')):
            if not os.path.exists(pf): continue
            L=open(pf,encoding='utf-8',newline='').read().split('\n'); ch=False
            for k,l in enumerate(L):
                if '|' not in l or not l.split('|',1)[0].isdigit(): continue
                i=int(l.split('|',1)[0]); t=l.split('|',1)[1]
                if i>len(o): continue
                src=o[i-1]
                if not stretched_en(src) or stretched_pt(t) or '<3' in t[-4:]: continue
                m=TAIL.match(t)
                if not m or m.group(2).lower() in EXC or '<' in t[t.rfind(' ')+1:]: continue
                w=m.group(2)
                if any(ch in 'áéíóúâêôãõàç' for ch in w[-3:].lower()): continue
                new=m.group(1)+w+w[-1]+m.group(3)+m.group(4)+m.group(5)
                L[k]=f'{i}|'+new; ch=True; done+=1
                if len(samples)<3: samples.append((t,new))
            if ch and APPLY: open(pf,'w',encoding='utf-8',newline='').write('\n'.join(L))
        tot+=done
        print(f'{c:26s} +{done:3d}  ',samples[:2])
print('total',tot,'(aplicado)' if APPLY else '(simulacao)')
