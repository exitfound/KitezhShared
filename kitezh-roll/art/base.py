import math,re,random
import os; S=os.path.dirname(os.path.abspath(__file__))+'/build'
NUM=re.search(r'<path d="([^"]+)" fill="#1B0B2E"/>',open(''+__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/crystal.svg').read()).group(1)
def mix(a,b,t):
    pa,pb=([int(c[i:i+2],16) for i in (1,3,5)] for c in (a,b)); return '#'+''.join(f'{round(x+(y-x)*t):02X}' for x,y in zip(pa,pb))
# свет сверху слева
LV=[.78,.5,.28,.08,.2,.34,.62,.82,1]
def tonal(d,m,l): return [mix(d,m,v*2) if v<.5 else mix(m,l,v*2-1) for v in LV]
def faces(R=43,r=25.5):
    pt=lambda q,a:(50+q*math.sin(math.radians(a)),50-q*math.cos(math.radians(a)))
    h=[pt(R,a) for a in range(0,360,60)];t=[pt(r,a) for a in(0,120,240)]
    return h,t,[(h[0],h[1],t[0]),(h[1],t[1],t[0]),(h[1],h[2],t[1]),(h[2],h[3],t[1]),(h[3],t[2],t[1]),(h[3],h[4],t[2]),(h[4],h[5],t[2]),(h[5],t[0],t[2]),(h[5],h[0],t[0]),tuple(t)]
def P(ps): return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in ps)+'Z'
def gem(size,cols,center,line,lw=1.6,rim=3,num=None,style='',shift=None):
    small=size<60
    h,t,f=faces(45 if small else 43,25)
    if small: lw,rim,num=lw*1.5,rim*1.5,None
    b=''.join(f'<path d="{P(p)}" fill="{c}"/>' for p,c in zip(f,cols+[center]))
    if shift: b=f'<g transform="translate({shift} {shift})">{b}</g>'
    b+=''.join(f'<path d="{P(p)}" fill="none" stroke="{line}" stroke-width="{lw}" stroke-linejoin="round"/>' for p in f)
    b+=f'<path d="{P(h)}" fill="none" stroke="{line}" stroke-width="{rim}" stroke-linejoin="round"/>'
    if num: b+=f'<path d="{NUM}" fill="{num}"/>'
    return f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 100 100" style="display:block;flex:none;{style}">{b}</svg>'
def inside(p,x,y):
    s=[(b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]) for a,b in zip(p,p[1:]+p[:1])]; return all(v>=0 for v in s) or all(v<=0 for v in s)
def segd(a,b,x,y):
    dx,dy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)));return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
def grid(n,cols,center,line,edge=.5):
    h,t,f=faces(48,27);c=100/n;g=[]
    for j in range(n):
        row=[]
        for i in range(n):
            x,y=(i+.5)*c,(j+.5)*c;v=None
            for p,col in zip(f,cols+[center]):
                if inside(p,x,y): v=col;break
            if v and line and any(segd(a,b,x,y)<c*edge for p in f for a,b in zip(p,p[1:]+p[:1])): v=line
            row.append(v)
        g.append(row)
    return g
def pix(size,g,style=''):
    n=len(g);b=''
    for j,r in enumerate(g):
        i=0
        while i<n:
            k=i
            while k<n and r[k]==r[i]:k+=1
            if r[i]: b+=f'<rect x="{i}" y="{j}" width="{k-i}" height="1" fill="{r[i]}"/>'
            i=k
    return f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 {n} {n}" shape-rendering="crispEdges" style="display:block;flex:none;{style}">{b}</svg>'
def stitch(cells,w,h,px,col,sw=.34,style=''):
    """cells: {цвет:[(x,y)]} или список"""
    d=cells if isinstance(cells,dict) else {col:cells}
    b=''.join(f'<path d="{"".join(f"M{x+.14:g} {y+.14:g}l.72 .72m0-.72l-.72 .72" for x,y in v)}" stroke="{k}" stroke-width="{sw}" stroke-linecap="round" fill="none"/>' for k,v in d.items())
    return f'<svg aria-hidden="true" width="{w*px:g}" height="{h*px:g}" viewBox="0 0 {w} {h}" style="display:block;flex:none;{style}">{b}</svg>'
SCENE='<svg aria-hidden="true" width="400" height="598" viewBox="0 0 400 598" preserveAspectRatio="none" style="position:absolute;inset:0"><defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#7d95a6"/><stop offset=".5" stop-color="#b3b6a6"/><stop offset="1" stop-color="#5c6650"/></linearGradient><filter id="bl"><feGaussianBlur stdDeviation="7"/></filter></defs><rect width="400" height="598" fill="url(#sky)"/><g filter="url(#bl)"><path d="M-20 330L70 190L150 300L240 150L420 340V620H-20Z" fill="#6d7f84"/><path d="M-20 400Q100 330 210 390T420 370V620H-20Z" fill="#59684d"/><path d="M-20 500Q130 430 260 500T420 480V620H-20Z" fill="#3f4c38"/><path d="M330 470V300l-26 60 14-4-26 60 16-5-18 59h80l-18-59 16 5-26-60 14 4Z" fill="#33402f"/></g></svg>'
def board(title,css,font,panel,cards,cat,logos):
    body=f'''<div class="root"><h1>{title}</h1><div class="cols">
<div class="col"><span class="cap">Панель и окно на видео</span><div class="pn">{panel}</div></div>
<div class="col"><span class="cap">Карточки на стриме</span><div class="sc">{SCENE}<div class="cards">{cards}</div></div></div>
<div class="col"><span class="cap">Картинка в каталоге</span><div class="cat">{cat}</div><span class="cap" style="margin-top:22px">Логотип: 160, 48 и 24 у плеера</span><div class="lg">{logos}</div></div>
</div></div>'''
    base='''body{margin:0}a{color:#bf94ff}a:hover{color:#d9c2ff}.root,.root *{box-sizing:border-box}
.root{width:1240px;height:772px;padding:40px;background:#18181b;color:#efeff1;font-family:'Golos Text',system-ui,sans-serif}
.root h1{margin:0 0 18px;font-size:28px;line-height:34px;font-weight:600}.cols{display:flex;gap:40px}.col{display:flex;flex-direction:column;gap:10px}
.cap{font-size:14px;line-height:20px;color:#adadb8}.pn{width:380px;height:598px;position:relative;overflow:hidden}.sc{width:400px;height:598px;position:relative;overflow:hidden}
.cards{position:absolute;left:18px;top:18px;width:364px;display:flex;flex-direction:column;gap:12px}.cat{width:300px;height:200px;position:relative;overflow:hidden}
.lg{display:flex;align-items:flex-end;gap:22px}.pl{display:flex;padding:12px;border-radius:8px;background:#0e0e10}.pl>div{padding:6px;border:2px solid #9147ff;border-radius:6px}
.pn b,.cards b{font-weight:inherit}'''
    link=f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;600;700&amp;{font}&amp;display=swap">'
    return base+'\n'+css,link,body
def logos(a,b,c): return f'{a}{b}<div class="pl"><div>{c}</div></div>'
def emit(name,title,css,link,body):
    t=f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{link}
<style>
{css}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1240,"height":772}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
    assert '{{' not in body
    open(f'{S}/cv/project/{name}.dc.html','w').write(t)
    open(f'{S}/prev/{name}.html','w').write(f'<!doctype html><meta charset=utf-8>{link}<style>{css}</style>{body}')
PL=[('ladoga_kot',97,[]),('svetloyar',81,['щит','удача']),('velesmir',64,['удержание']),('zvonar_77',40,[]),('domovoy',22,['оберег']),('gusli_bro',3,['проклятие','удушение'])]
