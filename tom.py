import glob,os,re,sys
sys.stdout=__import__('io').TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
def rd(p): return open(p,encoding='utf-8',newline='').read().replace('\r','').split('\n')
def load(c):
    o=rd(f'orig/{c}.txt')[:-1]; pt={}
    for pf in [f'pt/{c}.txt']+sorted(glob.glob(f'pt/{c}.part*.txt')):
        if os.path.exists(pf):
            for l in rd(pf):
                if '|' in l and l.split('|',1)[0].isdigit(): pt[int(l.split('|',1)[0])]=l.split('|',1)[1].replace('\s',' ')
    return o,pt
def final(s):
    out=[]
    for ch in re.sub(r'<3+','',s).rstrip('~'):
        if ch=='<':
            if out: out.pop()
        else: out.append(ch)
    return ''.join(out)
STRETCH=re.compile(r'([a-zà-ú])\1\s*[?!.)\]]*\s*(?:[:;=]\S+)?\s*$')
def stats(lines):
    n=len(lines)
    if not n: return None
    st=sum(1 for s in lines if STRETCH.search(s))
    low=sum(1 for s in lines if s==s.lower())
    emo=sum(1 for s in lines if re.search(r'(=p|:p|=\]|xD|;\)|:\)|D:|<3)',s))
    ln=sum(len(s) for s in lines)/n
    return n,100*st/n,100*low/n,100*emo/n,ln
words={'cara':r'\bcara\b','mano':r'\bmano\b','né':r'\bné\b','tá':r'\btá\b','tô':r'\btô\b','pra':r'\bpra\b','porra':r'\bporra\b','merda':r'\bmerda\b','foda':r'\bfod','vc/blz/kkk':r'\b(vc|blz|kkk+|tb|pq|hj)\b','legal':r'\blegal\b','demais':r'\bdemais\b','beleza':r'\bbeleza\b','haha':r'\bhaha','lol':r'\blol\b','a gente':r'\ba gente\b'}
def row(label,lines):
    s=stats(lines)
    if not s: return
    n,st,low,emo,ln=s
    print(f'{label:34s} n={n:4d} estica={st:4.1f}% minus={low:5.1f}% emot={emo:4.1f}% tam={ln:5.1f}')
for who in ['Emily','Evelyn']:
    print('=====',who)
    classes=[os.path.basename(f)[:-4] for f in sorted(glob.glob(f'orig/Chapter*{who}Script.txt'))]
    tot={w:0 for w in words}; totn=0
    for c in classes:
        o,pt=load(c)
        po=[o[i-1] for i in sorted(pt) if '~' not in o[i-1] and len(o[i-1])>25 and o[i-1].lower()==o[i-1]]
        pp=[final(pt[i]) for i in sorted(pt) if '~' not in o[i-1] and len(o[i-1])>25 and o[i-1].lower()==o[i-1]]
        row(c+' EN',po); row(c+' PT',pp)
        for w,rx in words.items(): tot[w]+=sum(len(re.findall(rx,s)) for s in pp)
        totn+=len(pp)
    print('  palavras por 100 falas (PT):',{w:round(100*v/totn,1) for w,v in tot.items() if v})
