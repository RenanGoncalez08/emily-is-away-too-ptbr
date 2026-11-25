import glob,os,re,sys
sys.stdout=__import__('io').TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
exec(open('tom.py',encoding='utf-8').read().split("STRETCH=")[0].replace("sys.stdout=__import__('io').TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')",""))
RX=re.compile(r'\b(massa|irado|da hora|daora|firmeza|suave|tranquilo|mano|véi|entretanto|porém|contudo|todavia|portanto|somente|ademais|poderia|gostaria|deveria|ao invés|vc|blz|kkk+|tb|pq|hj|cara|beleza|fala aí|bacana|maneiro|legalzinho|bagulho|trampo|rolê|zoeira|sinistro)\b',re.I)
for f in sorted(glob.glob('orig/*.txt')):
    c=os.path.basename(f)[:-4]
    if not (c.startswith('Chapter') or c.startswith('Secret')): continue
    o,pt=load(c)
    for i in sorted(pt):
        t=final(pt[i])
        m=RX.search(t)
        if m: print(f'{c} {i} [{m.group()}] EN:{o[i-1][:70]!r} PT:{pt[i][:90]!r}')
