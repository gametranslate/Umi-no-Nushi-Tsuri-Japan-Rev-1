"""Ảnh chân dung + lưới điểm yếu 35 con vật → data/guide/foe/<n>.png (ảnh gốc 256×224)"""
import os,sys; sys.path.insert(0,'adapter'); src=open('adapter/clips.py',encoding='utf-8').read().split("if __name__")[0]; exec(src.replace("REmu(","Emu("))
os.makedirs('data/guide/foe',exist_ok=True); g=G('en')
for n in range(1,36):
    f='data/guide/foe/%02d.png'%n
    if os.path.exists(f): continue
    foe(g,n); e=g.e; e.run(200)
    Image.fromarray(np.asarray(e.img())[:224]).save(f); print(n,flush=True)
