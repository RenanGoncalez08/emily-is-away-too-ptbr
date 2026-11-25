import glob,os,sys,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8',errors='replace')
def files(c): return [f'pt/{c}.txt']+sorted(glob.glob(f'pt/{c}.part*.txt'))
def setline(c,idx,old,new):
    for f in files(c):
        if not os.path.exists(f): continue
        L=open(f,encoding='utf-8',newline='').read().split('\n')
        for k,l in enumerate(L):
            if l.startswith(f'{idx}|'):
                cur=l.split('|',1)[1]
                if old not in cur: print('PULOU (texto diferente):',c,idx,repr(cur)); return
                L[k]=f'{idx}|'+(cur.replace(old,new) if new is not None and not new.startswith('=') else new[1:])
                open(f,'w',encoding='utf-8',newline='').write('\n'.join(L)); print('ok',c,idx,'->',L[k].split('|',1)[1]); return
    print('NAO ACHOU',c,idx)
# (classe, idx, trecho antigo, novo)  — novo iniciado com '=' substitui a linha inteira
R=[
('Chapter2EmilyScript',291,'beleza','certo'),
('Chapter3EmilyScript',6,'e aí, mano','fala aí!'),
('Chapter3EmilyScript',9,'e aí, mano','fala aí!'),
('Chapter2EmilyScript',327,'gostaria','queria'),
('Chapter2EmilyScript',357,'porém','né'),
('Chapter2EmilyScript',360,'porém','né'),
('Chapter4PMEmilyScript',189,'beleza','que legal'),
('Chapter4PMEmilyScript',393,'beleza','que legal'),
('Chapter4PMEmilyScript',394,'tranquilo','ok'),
('Chapter4PMEmilyScript',386,'você gostaria de ir','você quer ir'),
('Chapter5PMEmilyScript',899,'beleza','que legal'),
('Chapter5PMEmilyScript',1336,'beleza','que legal'),
('Chapter5PMEmilyScript',1351,'beleza','que legal'),
('Chapter5PMEmilyScript',1327,'você gostaria de fazer','você quer fazer'),
('Chapter5PMEmilyScript',1328,'eu gostaria de','eu queria'),
('Chapter5PMEmilyScript',57,'não poderia','não podia'),
('Chapter1EvelynScript',293,'eu gostaria','eu ia adorar'),
('Chapter1EvelynScript',296,'eu gostaria','eu ia adorar'),
('Chapter2EvelynScript',717,'tranquilo','ok'),
('Chapter2EvelynScript',151,'tranquilo','ok'),
('Chapter3EvelynScript',738,'você gostaria de fazer','você quer fazer'),
('Chapter4PVEvelynScript',392,'você gostaria de ir','você quer ir'),
('Chapter5PVEvelynScript',1320,'você gostaria de fazer','você quer fazer'),
('Chapter5PVEvelynScript',1321,'eu gostaria de','eu queria'),
('Chapter5PVEvelynScript',65,'não poderia','não podia'),
]
for r in R: setline(*r)
