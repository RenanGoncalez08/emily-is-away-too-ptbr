import glob,os,re,sys,random
sys.stdout=__import__('io').TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
exec(open('tom.py',encoding='utf-8').read().split("STRETCH=")[0].replace("sys.stdout=__import__('io').TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')",""))
FORMAL={'poderia/gostaria':r'\b(poderia|gostaria|deveria|seria possível)\b','estou/está':r'\b(estou|estamos|estão|está)\b','formal conj':r'\b(entretanto|porém|contudo|todavia|portanto|somente|ademais)\b','vocês':r'\bvocês\b','ao invés/mim+inf':r'\b(ao invés|para mim (fazer|ir|ver))\b','mano/véi':r'\b(mano|véi|meu irmão|parceiro|brother)\b','gírias BR':r'\b(massa|irado|da hora|daora|top demais|firmeza|valeu mesmo|tranquilo|suave)\b','tradução literal?':r'\b(eu sou bom|isso é muito|você é um|fazer sentido)\b'}
for who in ['Emily','Evelyn']:
    print('=====',who)
    for c in [os.path.basename(f)[:-4] for f in sorted(glob.glob(f'orig/Chapter*{who}Script.txt'))]:
        o,pt=load(c)
        L=[final(pt[i]) for i in sorted(pt) if '~' not in o[i-1] and len(o[i-1])>25]
        n=len(L)
        res={k:round(100*sum(len(re.findall(rx,s)) for s in L)/n,1) for k,rx in FORMAL.items()}
        print(f'{c:26s} n={n:4d}',{k:v for k,v in res.items() if v})
