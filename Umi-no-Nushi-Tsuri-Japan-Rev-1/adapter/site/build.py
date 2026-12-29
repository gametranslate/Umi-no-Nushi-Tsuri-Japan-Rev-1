import re,base64,html,shutil
from data_mod import *
import mapsgen as MG
G='/home/claude/umi_guide/1_guide/'; ONI='/home/claude/oni/oni_guide_complete/1_guide/'
U='/guides/umi-no-nushi-tsuri/'; POST='/umi-no-nushi-tsuri-english-patch/'; UP='/wp-content/uploads/2026/12/'; DATE='December 23, 2026'
src=open(ONI+'2-complete-walkthrough.html',encoding='utf-8').read()
CSS=re.search(r'<style.*?</style>',src,re.S)[0].replace('oni-guide','umi-guide')
sc=re.search(r'<script data-js="([^"]+)">(.*?)</script>',src,re.S); js=base64.b64decode(sc[1]).decode().replace('oni-guide','umi-guide').replace("'oniGuide.v1'","'umiGuide.v1'"); assert "KEY='umiGuide.v1'" in js and 'oni-' not in js
JS='<script data-js="%s">%s</script>'%(base64.b64encode(js.encode()).decode(),sc[2])
P="""................
...........kk...
..........kbk...
........kkkk....
.kk...kkbbbbkk..
.kbk.kbbbbbbbbk.
.kbbkbbbwbbbbbk.
..kbbbbbbbbbkbbk
..kbbbbbbbbbbbbk
.kbbkyybbbbbbkk.
.kbk.kyyyyyykr..
.kk...kkkkkk..r.
.........k....r.
...........r..r.
............rr..
................""".split('\n')
C={'k':'#16233a','b':'#1a6fe0','w':'#fff6dc','y':'#ffc233','r':'#d63a2f'}
ICON='<svg class="og-heroicon" viewBox="0 0 16 16" width="112" height="112" shape-rendering="crispEdges" role="img" aria-label="Pixel art fish on a hook" xmlns="http://www.w3.org/2000/svg">'+''.join('<rect x="%d" y="%d" width="1" height="1" fill="%s"/>'%(x,y,C[c]) for y,r in enumerate(P) for x,c in enumerate(r) if c in C)+'</svg>'
e=lambda s:html.escape(s,quote=False)
def hero(k,t,sub,upd=1): return '<header class="og-hero">%s<div><p class="og-kicker">%s</p><p class="og-title">%s</p><p class="og-sub">%s</p>%s</div></header>'%(ICON,k,t,sub,'<p class="og-meta">Last updated: %s</p>'%DATE if upd else '')
PG={'walk':(U+'complete-walkthrough/','🗺️','Complete Walkthrough','Every area, step by step'),'fish':(U+'fish-list/','🐟','Fish List','All 109 species: where, when and what bait'),'animals':(U+'animals/','🦀','Animal Guide','35 opponents and their weak points'),'secrets':(U+'secrets/','🔍','Secrets &amp; Hidden Mechanics','What the code reveals')}
def related(me): return '<nav class="og-related" aria-label="Related guides"><p class="og-h3">Looking for something specific?</p><div class="og-callouts">'+''.join('<a class="og-callout og-rel" href="%s"><span class="og-emoji">%s</span><b>%s</b><span>%s</span></a>'%v for k,v in PG.items() if k!=me)+'</div></nav>'
BAR='<div class="og-bar" id="og-bar"><input type="search" id="og-q" placeholder="Search: %s" aria-label="Search this page"><label class="og-tog"><input type="checkbox" id="og-hide"> Hide done</label><span class="og-count" id="og-count" aria-live="polite"></span><button type="button" class="og-next" id="og-next" hidden>Next match ↓</button><div class="og-prog" title="Checklist progress"><div class="og-progbar"><span id="og-progfill"></span></div><span id="og-progtxt"></span></div></div><p class="og-nores" id="og-nores" hidden>Nothing on this page matches your search. Try a shorter word, or clear the box.</p>'
def page(f,body): open(G+f,'w',encoding='utf-8').write('<div id="umi-guide" class="og">\n%s\n%s\n%s\n</div>\n'%(CSS,body,JS))
fid=lambda f:'fish-%03d'%f['i']
def table(head,rows,cls='',stack=1,attrs=None):
    h=''.join('<th>%s</th>'%x for x in head); o=[]
    for i,r in enumerate(rows):
        o.append('<tr%s>'%((' '+attrs[i]) if attrs else '')+''.join('<td%s data-label="%s">%s</td>'%(' class="og-num"' if isinstance(c,tuple) else '',re.sub('<[^>]+>','',head[k]),c[0] if isinstance(c,tuple) else c) for k,c in enumerate(r))+'</tr>')
    return '<div class="og-tablewrap%s"><table class="og-table%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%(' og-stackwrap' if stack else '',' og-stack' if stack else '',h,''.join(o))
def fig(file,title,alt,leg): return '<figure class="og-map"><figcaption><b>%s</b></figcaption><a href="%s%s" target="_blank" rel="noopener"><img loading="lazy" decoding="async" src="%s%s" alt="%s"></a>%s</figure>'%(title,UP,file,UP,file,alt,'<ul class="og-legend">%s</ul>'%leg if leg else '')
CK='<input type="checkbox" class="og-ck" data-id="%s" aria-label="Mark done">'
KC={'fish':'og-k-ally','mid':'og-k-youkai','big':'og-k-event','lord':'og-k-summon','npc':'og-k-event','chest':'og-k-chest','shop':'og-k-shop'}
def fishfig(m):
    a=AR[m-1]; L=[(k,f,len(f['spots'][a])) for k,f in enumerate(sorted([f for f in FISHL if a in f['spots']],key=lambda f:f['name']),1)]
    leg=''.join('<li class="og-f" data-id="%s"><span class="og-dot %s">%d</span><span>%s <b>%s</b> · %d spot%s%s</span></li>'%(fid(f),KC[MG.kind(f)],k,CK%fid(f),e(f['name']),c,'' if c==1 else 's',' · night only' if f['night'] and not f['day'] else '') for k,f,c in L)
    return fig('umi-fish-map-%s.webp'%MG.SL[a],'%s: fishing spots (%d species)'%(a,len(L)),'Map of every fishing spot in the %s area of Umi no Nushi Tsuri, numbered by species'%a,leg)
def placefig(m):
    a=AR[m-1]; leg=''
    for q in MG.PLACES[m]:
        leg+='<li%s><span class="og-dot %s">%s</span><span>%s%s%s</span></li>'%(' class="og-f" data-id="%s"'%q[5] if q[1]=='chest' else '',KC[q[1]],q[0],CK%q[5]+' ' if q[1]=='chest' else '',q[4],' <a class="og-jump" href="#%s">checklist</a>'%q[5] if len(q)>5 else '')
    return fig('umi-place-map-%s.webp'%MG.SL[a],'%s: people and places'%a,'Map of the %s area of Umi no Nushi Tsuri with shops, save points and people'%a,leg)
def maps(m,places=1): return '<details class="og-det og-maps" open><summary>🗺️ Maps for this chapter (%d)</summary><div class="og-detbody"><p class="og-small og-mapnote">Numbers on the fishing map are species; the same species keeps the same tick on every page. Blue: up to 50 cm. Green: up to 1 m. Orange: over 1 m. Purple: a Lord. Tap a map to open it full size.</p>%s%s</div></details>'%(1+places,placefig(m) if places else '',fishfig(m))
def step(ch,i,k,t): return '<li class="og-f og-t-%s" data-id="ch%02d-s%02d"><input type="checkbox" class="og-ck og-ck-step" data-id="ch%02d-s%02d" aria-label="Mark done"><div class="og-stxt"><span class="og-chip %s">%s</span>%s</div></li>'%(k,ch,i,ch,i,k,{'main':'Main','side':'Side','tip':'Tip','warn':'Warning'}[k],t)
def item(id,kind,title,**dl): return '<div class="og-item og-f" id="%s" data-id="%s"><div class="og-ihead">%s<div style="flex:1"><span class="og-kind">%s</span><div class="og-ititle">%s</div></div></div><dl>%s</dl></div>'%(id,id,CK%id,kind,title,''.join('<dt>%s</dt><dd>%s</dd>'%(k,v) for k,v in dl.items()))
def boardtxt(): pass
def chapter(no,title,areas,intro,steps,items,extra='',mp=''):
    c='chapter-%02d'%no; J=lambda s:re.sub(r'\[\[([a-z0-9-]+)\]\]',r'<a href="#\1" class="og-jump">→ checklist</a>',s)
    return '<section class="og-ch" id="%s"><div class="og-ch-head"><span class="og-chnum">%02d</span><div style="flex:1;min-width:0"><span class="og-chkick">CHAPTER %02d</span><h2>%s</h2></div><span class="og-chprog" data-chp="%s"></span></div><p class="og-areas">📍 %s</p><p class="og-intro">%s</p><h3 class="og-h3">Walkthrough</h3><ol class="og-steps">%s</ol>%s%s%s</section>'%(c,no,no,title,c,areas,intro,''.join(step(no,i,k,J(t)) for i,(k,t) in enumerate(steps,1)),extra,'<h3 class="og-h3">Checklist</h3><div class="og-items">%s</div>'%''.join(items) if items else '',mp)
def shops(a):
    L=SHOP[a]; nm=['Rods','Sinkers','Hooks','Floats','Baskets','Rigs','Bait','Lures','Flies','Items','Lunch']; rows=[]
    for t,(h,l) in zip(nm,L):
        seen=[]
        for x,p in l:
            if (x,p) not in seen: seen.append((x,p))
        rows.append(['<b>%s</b>'%t,' · '.join('%s&nbsp;%d¥'%(e(x),p) for x,p in seen)])
    return '<details class="og-det og-shop"><summary>🛒 Tackle shop stock: %s</summary><div class="og-detbody">%s</div></details>'%(a,table(['Counter','Stock and price'],rows))
F=lambda nm:'<a href="%sfish-list/#%s">%s</a>'%(U,fid(next(f for f in FISHL if f['name']==nm)),nm)
exec(open('/home/claude/umi_guide/content.py',encoding='utf-8').read())
