import UnityPy, sys, json
env=UnityPy.load(sys.argv[1]+'/resources.assets')
for o in env.objects:
    if o.type.name=='MonoBehaviour':
        try: d=o.read()
        except Exception as e: continue
        if getattr(d,'m_Name','')=='FORCED SQUARE 16x':
            tt=o.read_typetree()
            print([k for k in tt.keys()])
            fi=tt.get('m_fontInfo'); print('fontInfo',fi)
            gl=tt.get('m_glyphInfoList'); print(len(gl)); print(gl[0]); print(gl[40])
            print({k:v for k,v in tt.items() if k not in('m_glyphInfoList','m_kerningInfo','m_fontInfo')})
    if o.type.name=='Texture2D':
        d=o.read()
        if d.m_Name=='FORCED SQUARE 16x Atlas':
            print('atlas',d.m_Width,d.m_Height,d.m_TextureFormat)
            d.image.save('atlas_orig.png')
