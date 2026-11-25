import UnityPy, sys, struct
env=UnityPy.load(sys.argv[1]+'/resources.assets')
for o in env.objects:
    if o.type.name=='MonoBehaviour':
        raw=o.get_raw_data()
        if b'FORCED SQUARE 16x' in raw[:80]:
            print('path_id',o.path_id,'len',len(raw))
            open('forced_mb.bin','wb').write(raw)
            # header: GO ptr(12) enabled(4) script ptr(12) name
            p=28; l=struct.unpack('<i',raw[p:p+4])[0]; p+=4+l; p=(p+3)&~3
            print('after name',p)
            print('hdr ints/floats:',[struct.unpack('<i',raw[q:q+4])[0] for q in range(p,p+40,4)])
            # fontInfo is at p+...; print region before glyph table at 176
            print('pre-glyph floats:',[round(struct.unpack('<f',raw[q:q+4])[0],3) for q in range(p,176,4)])
            n=struct.unpack('<i',raw[172:176])[0]; print('n',n)
            for k in (0,1,33,40):
                rec=raw[176+k*32:176+k*32+32]
                print(k,struct.unpack('<i7f',rec))
