import UnityPy,sys,struct,re,json
G=sys.argv[1]; out={}
for lv in ['level0','level1','level2','level3','level4','globalgamemanagers','resources.assets','sharedassets0.assets','sharedassets1.assets','sharedassets2.assets','sharedassets3.assets','sharedassets4.assets']:
    env=UnityPy.load(G+'/'+lv)
    rows=[]
    for o in env.objects:
        if o.type.name!='MonoBehaviour': continue
        raw=o.get_raw_data()
        if len(raw)<40: continue
        i=0
        while i<len(raw)-8:
            n=struct.unpack_from('<i',raw,i)[0]
            if 2<=n<=4000 and i+4+n<=len(raw):
                b=raw[i+4:i+4+n]
                try: s=b.decode('utf-8')
                except: s=None
                if s and re.search(r'[A-Za-z]{2}',s) and all(c>=' ' or c in '\n\r\t' for c in s) and len(re.findall(r'[A-Za-z ]',s))>0.6*len(s):
                    rows.append((o.path_id,i,s)); i+=4+n; i=(i+3)&~3; continue
            i+=4
    out[lv]=rows
    print(lv,len(rows))
json.dump(out,open('scene_strings.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
