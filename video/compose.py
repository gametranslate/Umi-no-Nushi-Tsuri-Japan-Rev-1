"""Ghép video: mỗi đoạn một file mp4 (cùng thông số), nối bằng concat -c copy, tiếng ghép riêng."""
import json,os,subprocess,sys,textwrap,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
os.chdir('/home/claude/video'); from script import S,CH
V=json.load(open('voice.json')); W,H=1920,1080; FPS=30; SR=48000
os.makedirs('st',exist_ok=True); os.makedirs('seg',exist_ok=True)
BLUE=(26,111,224); DEEP=(15,63,143); YEL=(255,194,51); INK=(22,35,58)
P=lambda n:ImageFont.truetype('fonts/ps2p.ttf',n); I=lambda n,b='SemiBold':ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%b,n)
def bg():
    im=Image.new('RGB',(W,H),BLUE); d=ImageDraw.Draw(im)
    for x in range(0,W,40): d.line((x,0,x,H),fill=(34,119,231))
    for y in range(0,H,40): d.line((0,y,W,y),fill=(34,119,231))
    return im
BG=bg()
def frame(d,x,y,w,h): d.rectangle((x-6+10,y-6+12,x+w+5+10,y+h+5+12),fill=DEEP); d.rectangle((x-6,y-6,x+w+5,y+h+5),fill=INK)
def sh(d,xy,t,f,fill,s=4,**k): d.text((xy[0]+s,xy[1]+s),t,font=f,fill=DEEP,**k); d.text(xy,t,font=f,fill=fill,**k)
def wrap(t,f,w):
    L=['']
    for x in t.split():
        if f.getlength((L[-1]+' '+x).strip())<=w: L[-1]=(L[-1]+' '+x).strip()
        else: L.append(x)
    return L
CF=I(34)
def caps(sub):
    """phụ đề: tối đa 2 dòng; câu dài tách làm nhiều phần theo tỉ lệ chữ"""
    o=[]
    for a,b,t in sub:
        L=wrap(t,CF,1500); G=[' '.join(L[i:i+2]) for i in range(0,len(L),2)]; n=sum(map(len,G)); x=a
        for q in G: y=x+(b-a)*len(q)/n; o.append((x,y,q)); x=y
    return o
def caption(im,t):
    if not t: return
    d=ImageDraw.Draw(im); L=wrap(t,CF,1500)
    if len(L)==2:
        w=int(CF.getlength(t)/2)
        while len(wrap(t,CF,w))>2: w+=20
        L=wrap(t,CF,w)
    h=44*len(L); y=1022-h//2
    w=max(CF.getlength(x) for x in L); d.rounded_rectangle(((W-w)/2-26,y-10,(W+w)/2+26,y+h+8),12,fill=(11,20,38))
    for i,x in enumerate(L): d.text((W/2,y+i*44+22),x,font=CF,fill='white',anchor='mm')
def panel(im,ch,bul,k):
    d=ImageDraw.Draw(im); x=1140
    d.text((x,66),'UMI NO NUSHI TSURI',font=P(18),fill=YEL)
    y=112
    if ch:
        for l in wrap(CH[ch],P(34),730): sh(d,(x,y),l,P(34),'white'); y+=54
    y=max(y+30,250)
    for i,b in enumerate(bul[:k]):
        L=b.split('|'); h=36+46*len(L); d.rectangle((x+8,y+10,x+720+8,y+h+10),fill=DEEP); d.rectangle((x,y,x+720,y+h),fill='white',outline=INK,width=5)
        d.rectangle((x+24,y+h/2-9,x+42,y+h/2+9),fill=YEL,outline=INK,width=3)
        for j,l in enumerate(L): d.text((x+66,y+20+46*j+22),l,font=I(36,'Bold'),fill=INK,anchor='lm')
        y+=h+30
    d.text((x,924),'GAMETRANSLATE.US',font=P(22),fill='white')
def dur(s): return 0.35+V[s[0]][0]+s[6]
def rd(f):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32); return a.reshape(-1,2).copy()
def mix(s,n):
    g=rd('clips/%s.wav'%(s[2]+('_en' if s[3]=='two' else ''))); v=rd('voice/%s.wav'%s[0])[:,0]; N=n*SR//FPS; o=np.zeros((N,2),np.float32)
    m=min(N,len(g)); o[:m]=g[:m]; r=np.sqrt((o**2).mean())+1e-6; o*=min(1.6,0.085/r)
    duck=np.ones(N,np.float32); a=int(.35*SR); b=min(N,a+len(v)); duck[max(0,a-int(.2*SR)):min(N,b+int(.15*SR))]=.30
    k=int(.25*SR); duck=np.convolve(np.pad(duck[::48],(k//48,k//48),'edge'),np.ones(k//48*2+1)/(k//48*2+1),'valid'); duck=np.interp(np.arange(N),np.arange(len(duck))*48,duck)
    o*=duck[:,None]; o[a:b]+=v[:b-a,None]*1.0; e=int(.12*SR); o[:e]*=np.linspace(0,1,e)[:,None]; o[-e:]*=np.linspace(1,0,e)[:,None]
    return o
ENC=['-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r',str(FPS),'-video_track_timescale','15360','-an']
def states(s,n):
    """danh sách (ảnh nền, thời lượng) theo phụ đề và gạch đầu dòng"""
    C=[(a+.35,b+.35,t) for a,b,t in caps(V[s[0]][1])]; T=n/FPS; sp=V[s[0]][0]; B=s[4]; ts={0.0,T}
    for a,b,t in C: ts|={a,b}
    bt=[.5+i*sp*.55/max(1,len(B)) for i in range(len(B))]; ts|=set(bt)
    ts=sorted({round(t*FPS)/FPS for t in ts if t<=T}); out=[]
    for a,b in zip(ts,ts[1:]):
        m=(a+b)/2; c=next((t for x,y,t in C if x<=m<y),''); k=sum(1 for t in bt if t<=m); out.append((c,k,b-a))
    return out
def layout(s,c,k):
    im=BG.copy(); d=ImageDraw.Draw(im)
    if s[3]=='one': frame(d,60,56,1024,896); panel(im,s[1],s[4],k)
    elif s[3]=='two':
        for x,t,col in ((116,'JAPANESE ORIGINAL','white'),(1036,'ENGLISH PATCH',YEL)): frame(d,x,190,768,672); sh(d,(x+384,140),t,P(30),col,4,anchor='mm')
        d.text((W/2,56),CH[s[1]].upper(),font=P(20),fill='white',anchor='mm')
    else: frame(d,60,56,1800,896)
    caption(im,c); return im
def seg(s):
    n=round(dur(s)*FPS); f='seg/%s.mp4'%s[0]; tmp='seg/%s.tmp.mp4'%s[0]; L=states(s,n); q=open('st/%s.txt'%s[0],'w'); q.write('ffconcat version 1.0\n')
    for i,(c,k,t) in enumerate(L): p='st/%s_%02d.png'%(s[0],i); layout(s,c,k).save(p,compress_level=1); q.write('file %s\nduration %.5f\n'%(os.path.basename(p),t))
    q.write('file %s\n'%os.path.basename(p)); q.close(); a=['ffmpeg','-v','error','-y','-f','concat','-i','st/%s.txt'%s[0]]
    pad='tpad=stop_mode=clone:stop_duration=30'
    if s[3]=='one': a+=['-i','clips/%s.mkv'%s[2]]; fc='[1:v]%s,scale=1024:896:flags=neighbor[g];[0:v]fps=30[b];[b][g]overlay=60:56:shortest=0[v]'%pad
    elif s[3]=='two': a+=['-i','clips/%s_jp.mkv'%s[2],'-i','clips/%s_en.mkv'%s[2]]; fc='[1:v]%s,scale=768:672:flags=neighbor[g];[2:v]%s,scale=768:672:flags=neighbor[h];[0:v]fps=30[b];[b][g]overlay=116:190[c];[c][h]overlay=1036:190[v]'%(pad,pad)
    else:
        m=Image.open('maps/x2_m%s.png'%s[2][-1]); w,h=m.size; T=n/FPS
        x='(iw-1800)*(t/%.3f)'%T if w>1810 else '0'; y='(ih-896)*(t/%.3f)'%T if h>910 else '0'
        if w>1810 and h>910: x='(iw-1800)*(0.5-0.5*cos(PI*t/%.3f))'%T
        Lb=Image.new('RGBA',(760,150),(0,0,0,0)); d=ImageDraw.Draw(Lb); d.rectangle((10,12,755,140),fill=DEEP); d.rectangle((0,0,745,128),fill='white',outline=INK,width=5); d.text((30,42),s[4][0],font=P(28),fill=INK,anchor='lm'); d.text((30,92),s[4][1],font=I(34,'Bold'),fill=BLUE,anchor='lm'); Lb.save('st/%s_l.png'%s[0])
        a+=['-loop','1','-framerate','30','-t','%.3f'%T,'-i','maps/x2_m%s.png'%s[2][-1],'-i','st/%s_l.png'%s[0]]
        cw=min(w,1800); fc="[1:v]crop=%d:896:x='%s':y='%s'[g];[0:v]fps=30[b];[b][g]overlay=%d:56[c];[c][2:v]overlay=90:86[v]"%(cw,x,y,60+(1800-cw)//2)
    fc=fc[:-3]+',format=yuv420p,fade=t=in:d=0.12,fade=t=out:st=%.3f:d=0.12[v]'%(n/FPS-.12)
    subprocess.run(a+['-filter_complex',fc,'-map','[v]','-frames:v',str(n)]+ENC+[tmp],check=True); os.rename(tmp,f); return f,mix(s,n)
def card(ch):
    n=96; im=BG.copy(); d=ImageDraw.Draw(im); sh(d,(W/2,430),'CHAPTER %d'%ch,P(30),YEL,4,anchor='mm')
    L=wrap(CH[ch],P(64),1600)
    for i,l in enumerate(L): sh(d,(W/2,560+i*100),l,P(64),'white',7,anchor='mm')
    im.save('st/c%d.png'%ch); f='seg/c%d.mp4'%ch
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i','st/c%d.png'%ch,'-vf','format=yuv420p,loop=-1:1,trim=duration=3.2,fade=t=in:d=0.25,fade=t=out:st=2.95:d=0.25','-frames:v',str(n)]+ENC+[f],check=True)
    g=rd('clips/opening.wav')[SR*4:SR*4+n*1600]; e=int(.5*SR); g=g*.55/ (np.sqrt((g**2).mean())/0.085+1e-6); g[:e]*=np.linspace(0,1,e)[:,None]; g[-e:]*=np.linspace(1,0,e)[:,None]; return f,g
def order():
    o=[]; c=0
    for s in S:
        if s[1]!=c: c=s[1]; o.append(('card',c))
        o.append(('seg',s))
    return o
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='still':       # xem thử khung hình
        for s in S:
            if s[0] in sys.argv[2:]: L=states(s,round(dur(s)*30)); c,k,t=L[-3 if len(L)>2 else 0]; layout(s,c,k).save('st/still_%s.png'%s[0])
        sys.exit()
    A=[]; F=[]; T=0; TL=[]; srt=[]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: res=list(ex.map(lambda x: card(x[1]) if x[0]=='card' else seg(x[1]),order()))
    ts=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,t*1000%1000)
    for (k,s),(f,a) in zip(order(),res):
        F.append(f); A.append(a); 
        if k=='card': TL.append((T,CH[s]))
        else:
            for x,y,t in caps(V[s[0]][1]): srt.append((T+x+.35,T+y+.35,t))
        T+=len(a)/SR
    open('list.txt','w').write(''.join("file '%s'\n"%f for f in F)); a=np.concatenate(A); pk=np.abs(a).max(); print('dài %.1f phút, đỉnh %.2f'%(T/60,pk)); a=np.tanh(a*1.15)*.95; sf.write('mix.wav',a,SR,subtype='PCM_16')
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out.mp4'],check=True)
    open('subs.srt','w',encoding='utf-8').write('\n'.join('%d\n%s --> %s\n%s\n'%(i+1,ts(a),ts(b),t) for i,(a,b,t) in enumerate(srt)))
    open('chapters.txt','w').write('0:00 Introduction\n'+''.join('%d:%02d %s\n'%(t//60,t%60,n) for t,n in TL)); print(open('chapters.txt').read())
