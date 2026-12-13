"""Затонувший Китеж, viewBox 0 0 380 122: кремль на холме, посад у стен. Краска каждого слоя смешана
с цветом воды: чем дальше слой, тем он бледнее и синее."""
import math
WATER='#151c52'
T=.4
def mix(a,b,t):
    pa,pb=([int(c[i:i+2],16) for i in (1,3,5)] for c in (a,b)); return '#'+''.join(f'{round(x+(y-x)*t):02x}' for x,y in zip(pa,pb))
PAL=dict(s='#E3E8F4',m='#B4BEDC',d='#838FBC',x='#4E5A92',w='#A88E80',v='#7E6864',u='#594A54',r='#75697A',q='#524A62',g='#DDB566',h='#A67F48',i='#F6E3AE',t='#6FA193',y='#496F72',n='#1C2456',l='#FFE3A0')
DARK=.85   # город темнее ещё на 15 %
def c(k): return mix('#000000',mix(PAL[k],WATER,T),DARK) if k not in 'ln' else mix(PAL[k],WATER,T*.62)
f=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.')
def P(d,k,**a): return f'<path d="{d}" fill="{c(k)}"'+''.join(f' {x.replace("_","-")}="{y}"' for x,y in a.items())+'/>'
def S(d,k,w=.5,o=1): return f'<path d="{d}" fill="none" stroke="{c(k)}" stroke-width="{w}"'+(f' opacity="{o}"' if o!=1 else '')+'/>'
def R(x,y,w,h,k): return P(f'M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}Z',k)
def poly(p,k): return P('M'+'L'.join(f'{f(x)} {f(y)}' for x,y in p)+'Z',k)
glow=[]
def lit(x,y,r=4): glow.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#g-w)"/>')
def slit(x,y,w=1,h=4,on=False):
    if on: lit(x,y+h/2,h)
    return P(f'M{f(x-w/2)} {f(y+h)}V{f(y+w/2)}a{f(w/2)} {f(w/2)} 0 0 1 {f(w)} 0V{f(y+h)}Z','l' if on else 'n')
def cross(x,y,h=5): return S(f'M{f(x)} {f(y)}v{f(-h)}M{f(x-h*.28)} {f(y-h*.62)}h{f(h*.56)}M{f(x-h*.15)} {f(y-h*.82)}h{f(h*.3)}','i',.45)
def dome(x,b,w,h,k='g',cr=5):
    """Луковица с тенью справа и бликом слева; тень – вторая буква пары цвета."""
    a=w/2;sh={'g':'h','t':'y','m':'d','r':'q'}[k]
    L=f'C{f(x-a*1.42)} {f(b-h*.3)} {f(x-a*.62)} {f(b-h*.62)} {f(x)} {f(b-h)}'
    Rr=f'C{f(x+a*.62)} {f(b-h*.62)} {f(x+a*1.42)} {f(b-h*.3)} {f(x+a*.7)} {f(b)}Z'
    return P(f'M{f(x-a*.7)} {f(b)}{L}{Rr}',k)+P(f'M{f(x+a*.25)} {f(b)}C{f(x+a*.75)} {f(b-h*.35)} {f(x+a*.3)} {f(b-h*.65)} {f(x)} {f(b-h)}{Rr}',sh)+S(f'M{f(x-a*.62)} {f(b-h*.16)}C{f(x-a*.85)} {f(b-h*.34)} {f(x-a*.5)} {f(b-h*.5)} {f(x-a*.25)} {f(b-h*.66)}','i',.6,.7)+(cross(x,b-h+.5,cr) if cr else '')
def drum(x,b,w,h,n=2,on=()):
    s=R(x-w/2,b-h,w,h,'s')+R(x+w*.08,b-h,w*.24,h,'m')+R(x+w*.32,b-h,w*.18,h,'d')+R(x-w/2-.5,b-h-.2,w+1,1,'m')+R(x-w/2-.4,b-h*.3,w+.8,.5,'d')
    for i in range(n): s+=slit(x-w/2+w*(i+.5)/n,b-h*.82,max(.8,w*.11),h*.48,i in on)
    return s
def zakomara(x,y,w,k,e): return P(f'M{f(x)} {f(y)}a{f(w/2)} {f(w*.52)} 0 0 1 {f(w)} 0Z',k)+S(f'M{f(x+.7)} {f(y)}a{f(w/2-.7)} {f(w*.42)} 0 0 1 {f(w-1.4)} 0',e,.45)
# ---------- собор: куб в четыре прясла, закомары, аркатурный пояс, пять глав
def cathedral(x,b):
    w,h=46,27;p=w/4;y=b-h
    s=''
    for dx,dh in((10,0),(36,0)): s+=drum(x+dx+3,y-2,6,9,1)+dome(x+dx+3,y-11,8.4,9.5,'t',3.6)     # задние главы
    s+=R(x,y,w,h,'s')+R(x+p*3,y,p,h,'m')+R(x+w-2.2,y,2.2,h,'d')
    for i in range(4): s+=zakomara(x+i*p,y+.2,p,'s' if i<3 else 'm','d')
    for i in range(5): s+=R(x+i*p-(0 if i==0 else .5 if i<4 else 1),y,1,h,'m' if i<4 else 'd')
    s+=R(x,y+h*.5,w,.7,'d')+S('M'+'M'.join(f'{f(x+1.4+j*1.9)} {f(y+h*.5+.7)}v2.2' for j in range(23)),'d',.4)
    for i in range(4): s+=slit(x+p*(i+.5),y+3.5,1.1,6.5,i==1)+(slit(x+p*(i+.5),y+h*.66,1,4) if i!=1 else '')
    q=x+p*1.5
    s+=P(f'M{f(q-3.4)} {b}v-5.6a3.4 3.6 0 0 1 6.8 0v5.6Z','m')+P(f'M{f(q-2.4)} {b}v-5.4a2.4 2.6 0 0 1 4.8 0v5.4Z','d')+P(f'M{f(q-1.5)} {b}v-5a1.5 1.7 0 0 1 3 0v5Z','n')
    s+=R(x-1,b-1.6,w+2,1.6,'d')
    s+=drum(x+6,y-1,6.4,10,2)+dome(x+6,y-11,9,10.5,'g',4)+drum(x+w-6,y-1,6.4,10,2)+dome(x+w-6,y-11,9,10.5,'g',4)
    s+=drum(x+w/2,y-2,10.5,15,3,(1,))+dome(x+w/2,y-17,14.5,17,'g',6)
    return s
# ---------- колокольня: три яруса, в двух – колокола
def belfry(x,b):
    s=''
    def tier(y,w,h):
        return R(x-w/2,y,w,h,'s')+R(x+w*.12,y,w*.22,h,'m')+R(x+w*.34,y,w*.16,h,'d')+R(x-w/2-.8,y-.9,w+1.6,1.1,'m')
    s+=tier(b-24,14,24)+slit(x-3.4,b-18,1,5)+slit(x+1,b-18,1,5)+P(f'M{f(x-3)} {b}v-5a2 2.2 0 0 1 4 0v5Z','n')+R(x-7.6,b-1.5,15.2,1.5,'d')
    for y,w,h in((b-38,11.4,13),(b-49,9,10)):
        s+=tier(y,w,h)
        for dx in(-w*.24,w*.2): s+=P(f'M{f(x+dx-1.5)} {f(y+h-1.5)}v{f(-h*.5)}a1.5 1.7 0 0 1 3 0v{f(h*.5)}Z','n')+P(f'M{f(x+dx-1)} {f(y+h-3.4)}q.2-2.4 1-2.5.8.1 1 2.5Z','g')
    s+=drum(x,b-49,6,8,2,(0,))+dome(x,b-57,8.6,11,'g',5)
    return s
# ---------- шатровая церковь: четверик, кокошники, восьмерик, гранёный шатёр
def tented(x,b):
    s=R(x-13,b-9,26,9,'s')+R(x+5,b-9,8,9,'m')+S('M'+'M'.join(f'{f(x-11+i*4.4)} {b}v-4a1.5 1.7 0 0 1 3 0v4' for i in range(6)),'d',.7)+poly([(x-14,b-9),(x-11,b-11.5),(x+11,b-11.5),(x+14,b-9)],'r')
    s+=R(x-8,b-25,16,14,'s')+R(x+2,b-25,6,14,'m')+R(x+6,b-25,2,14,'d')+slit(x-4,b-21,1.1,6,True)+slit(x+4,b-21,1.1,6)
    for i in range(3): s+=zakomara(x-8+i*5.33,b-24.8,5.33,'s' if i<2 else 'm','d')
    for i in range(2): s+=zakomara(x-5.4+i*5.4,b-27,5.4,'s' if i<1 else 'm','d')
    s+=R(x-5.4,b-35,10.8,8,'s')+R(x+1.2,b-35,4.2,8,'m')+R(x+3.8,b-35,1.6,8,'d')+slit(x-2.6,b-33.5,.9,4.5)+slit(x+2.2,b-33.5,.9,4.5)+R(x-6,b-35.6,12,1,'m')
    s+=poly([(x-6,b-35.4),(x,b-60),(x+6,b-35.4)],'m')+poly([(x-2,b-35.4),(x,b-60),(x+2.2,b-35.4)],'s')+poly([(x+2.2,b-35.4),(x,b-60),(x+6,b-35.4)],'d')
    return s
# ---------- палаты князя: два жилья, высокая кровля, крыльцо
def palace(x,b):
    s=R(x,b-17,28,17,'s')+R(x+20,b-17,8,17,'m')+R(x,b-9.2,28,.8,'d')+poly([(x-1.5,b-17),(x+4,b-27),(x+24,b-27),(x+29.5,b-17)],'r')+poly([(x+20,b-17),(x+24,b-27),(x+29.5,b-17)],'q')+S(f'M{x+4} {b-27}h20','g',.7)+S('M'+'M'.join(f'{f(x+3.5+i*3.2)} {b-17.4}l{f(.9-i*.12)} -9' for i in range(6)),'q',.35)
    for i in range(6): s+=R(x+2.3+i*4.2,b-14.6,2.2,3.8,'d')+slit(x+3.4+i*4.2,b-14.2,1.2,3.2,i in(1,4))
    for i in range(6): s+=slit(x+3.4+i*4.2,b-6.6,1.2,3)
    return s+R(x-.8,b-1.4,29.6,1.4,'d')
# ---------- стена и башни
def wall(x0,y0,x1,y1,h=11):
    n=int((x1-x0)/3.1);s=poly([(x0,y0),(x1,y1),(x1,y1-h),(x0,y0-h)],'s')+poly([(x0,y0),(x1,y1),(x1,y1-h*.28),(x0,y0-h*.28)],'m')
    for i in range(n):
        x=x0+(x1-x0)*i/n;y=y0+(y1-y0)*i/n-h+.3
        s+=P(f'M{f(x)} {f(y)}v-2.8l.95 .8.95-.8v2.8Z','s')
        if i%3==1: s+=R(x+.4,y+3,.6,1.7,'n')
    return s+S(f'M{f(x0)} {f(y0-h+1.6)}L{f(x1)} {f(y1-h+1.6)}','d',.5)
def tower(x,b,w,h,roof,gate=False):
    y=b-h
    s=poly([(x-w/2-1,b),(x-w/2,y),(x+w/2,y),(x+w/2+1,b)],'s')+poly([(x+w*.12,b),(x+w*.12,y),(x+w/2,y),(x+w/2+1,b)],'m')+poly([(x+w*.36,b),(x+w*.36,y),(x+w/2,y),(x+w/2+1,b)],'d')
    s+=R(x-w/2-1.1,y-4.2,w+2.2,4.6,'s')+R(x+w*.12,y-4.2,w*.38+1.1,4.6,'m')+S('M'+'M'.join(f'{f(x-w/2-.4+i*1.7)} {f(y+.4)}v1.3' for i in range(int(w/1.7)+1)),'d',.7)
    for i in range(int((w+2.2)/2.7)): s+=P(f'M{f(x-w/2-1+i*2.7)} {f(y-4)}v-2.5l.9 .7.9-.7v2.5Z','s')
    s+=poly([(x-w/2-.2,y-5),(x,y-5-roof),(x+w/2+.2,y-5)],'r')+poly([(x+w*.1,y-5),(x,y-5-roof),(x+w/2+.2,y-5)],'q')+S(f'M{x} {f(y-5-roof)}v-3.2l3 .9-3 1','g',.6)
    s+=slit(x-w*.2,y+3.5,.9,3)+slit(x+w*.2,y+3.5,.9,3)
    if gate: s+=P(f'M{f(x-3.6)} {b}v-7.5a3.6 4 0 0 1 7.2 0v7.5Z','d')+P(f'M{f(x-2.5)} {b}v-7a2.5 2.9 0 0 1 5 0v7Z','n')+S('M'+'M'.join(f'{f(x-1.7+i*1.1)} {b-.2}v-7.5' for i in range(4)),'u',.35)+R(x-1.5,y+8,3,3.4,'g')
    return s
# ---------- посад
def izba(x,b,w=20,on=True,k=1):
    h=w*.42;s=R(x,b-h,w,h,'w')+R(x+w*.7,b-h,w*.3,h,'v')+S('M'+'M'.join(f'{f(x-.7)} {f(b-h+i*1.7)}h{f(w+1.4)}' for i in range(1,int(h/1.7)+1)),'v',.45)
    s+=poly([(x-2.2,b-h+.4),(x+w*.5,b-h-w*.42),(x+w+2.2,b-h+.4)],'u')+poly([(x+.6,b-h+.2),(x+w*.5,b-h-w*.33),(x+w-.6,b-h+.2)],'w')+S('M'+'M'.join(f'{f(x+w*.5+d)} {b-h}v{f(-w*.33+abs(d)*.68)}' for d in(-6,-4,-2,0,2,4,6) if abs(d)<w*.42),'v',.4)+R(x+w*.72,b-h-w*.42,2,w*.22,'d')
    for i in range(3):
        q=x+w*(.16+.27*i);s+=R(q-.5,b-h*.68,2.8,3.4,'m')+R(q,b-h*.68+.5,1.8,2.4,'l' if on and i==1 else 'n')
        if on and i==1: lit(q+.9,b-h*.5,4)
    return s+R(x-.5,b-.9,w+1,.9,'u')
def woodchurch(x,b):
    s=R(x-9,b-13,18,13,'w')+R(x+3,b-13,6,13,'v')+S('M'+'M'.join(f'{f(x-9.6)} {f(b-13+i*1.8)}h19.2' for i in range(1,7)),'v',.45)+poly([(x-10.5,b-13),(x-6,b-17),(x+6,b-17),(x+10.5,b-13)],'u')
    s+=R(x-6,b-27,12,10.4,'w')+R(x+1.6,b-27,4.4,10.4,'v')+S('M'+'M'.join(f'{f(x-6)} {f(b-27+i*1.8)}h12' for i in range(1,6)),'v',.4)+poly([(x-8,b-26.4),(x,b-50),(x+8,b-26.4)],'u')+poly([(x-8,b-26.4),(x,b-50),(x+1,b-26.4)],'r')+S('M'+'M'.join(f'{f(x-7+i*.55)} {f(b-27.5-i*2.2)}h{f(14-i*1.3)}' for i in range(9)),'q',.35)
    return s+R(x-1.4,b-52,2.8,3,'w')+dome(x,b-51.6,4.8,6,'r',4)+slit(x-3,b-24,1,3.4)+slit(x+2.4,b-24,1,3.4)+P(f'M{f(x-2)} {b}v-6h4v6Z','n')+R(x-9.6,b-1,19.2,1,'u')
def hut(x,b):
    s=S(f'M{x+5} {b-13}l-1.600 5.500 2.200 3.500-.800 4M{x+14} {b-13}l1.600 5.500-2.200 3.500.800 4','h',1.5)+S(f'M{x+4.800} {b}l-3 .900M{x+4.800} {b}l2.600 1M{x+14.200} {b}l-2.600 1M{x+14.200} {b}l3 .900','h',.9)
    return s+f'<g transform="rotate(-3 {x+10} {b-18})">'+izba(x,b-12,19)+'</g>'
def idol(x,b): return P(f'M{f(x-2.6)} {b}v-15q0-3.500 2.600-4 2.600.500 2.600 4v15Z','m')+P(f'M{f(x+.6)} {b}v-18.800q2 .800 2 3.800v15Z','d')+P(f'M{f(x-3.300)} {f(b-15.500)}q.300-4 3.300-4.800 3 .800 3.300 4.800Z','x')+S(f'M{f(x-1.500)} {f(b-13)}h1M{f(x+.6)} {f(b-13)}h1M{x} {f(b-12.600)}v2.200M{f(x-1.100)} {f(b-9)}h2.300M{f(x-1.500)} {f(b-6.500)}l3 2-3 2','n',.5)
def boat(x,b): return f'<g transform="rotate(-7 {x+14} {b})">'+P(f'M{x} {b-5}q-2-4 1-6 1.500 3.500 5 4.500h16q4-1 5.500-5 3 2 1 6-3 5.500-8 5.500h-13q-5 0-7.500-5Z','v')+S(f'M{x+2} {b-3.600}q13 2.600 25 0M{x+3.500} {b-1.600}q11 2.200 22 0','u',.5)+S(f'M{x+14} {b-5}V{b-21}M{x+8} {b-18}l12 1.500','u',.9)+'</g>'
def fir(x,b,h,k='y'): return ''.join(poly([(x-h*.2*q,b-h*z),(x,b-h*(z+.42)),(x+h*.2*q,b-h*z)],k) for q,z in((1,0.05),(.8,.28),(.55,.52)))
def layer(t,fn):
    global T
    T=t;n=len(glow);s=fn();return s
back=layer(.9,lambda:''.join(fir(x,b,h) for x,b,h in((6,98,30),(15,99,22),(24,98,34),(92,90,20),(100,88,26),(272,86,24),(281,88,30),(290,91,22),(352,98,32),(362,99,24),(372,98,36))))
hill='<path d="M14 112Q80 102 108 92 140 84 190 83T268 90Q300 99 366 112Z" fill="%s"/>'%mix('#000000',mix('#4A5590',WATER,.86),DARK)
inner=layer(.72,lambda:palace(118,89)+tented(238,87)+belfry(220,86)+cathedral(160,86))
walls=layer(.74,lambda:wall(90,104,140,101)+wall(150,101,236,101)+wall(236,101,286,104)+tower(90,105,9,16,10)+tower(209.5,102,9,16,10)+tower(287,105,9,16,10)+tower(145,102.5,12,20,14,True))
front=layer(.76,lambda:izba(34,109,18)+woodchurch(68,110)+izba(8,112,21,False)+izba(298,110,17)+idol(328,111)+hut(344,110)+boat(236,117))
bed='<path d="M-300 109H0q30-4 70-2t76 1 80-2 70 1 50 0 34 2H680V130H-300Z" fill="#080a2a"/><path d="M-300 115H0q40-4 90-1.500t100 0 100-1 90 1.500H680V130H-300Z" fill="#04051a"/>'
rocks=''.join(f'<path d="M{x} {y}q{w*.12:g} {-w*.5:g} {w*.45:g} {-w*.5:g}t{w*.55:g} {w*.5:g}Z" fill="{k}"/>' for x,y,w,k in((28,114,9,'#0b0e35'),(100,113,12,'#0e123d'),(109,114,7,'#0a0d31'),(160,114,10,'#0b0e35'),(204,113,6,'#0e123d'),(284,113,9,'#0b0e35'),(334,114,8,'#0a0d31'),(371,113,9,'#0e123d')))
def weed(x,h,k,s): return f'<path d="M{x} 118q{-3*s} {-h*.25:g} 0 {-h*.5:g}t0 {-h*.5:g}" stroke="{k}" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
W1,W2='#122c4b','#153651'
weeds=''.join(weed(x,h,k,s) for x,h,k,s in((2,24,W1,1),(5.5,16,W2,-1),(31,13,W2,1),(55,17,W1,1),(58,11,W2,-1),(88,14,W1,-1),(128,12,W2,1),(131,18,W1,-1),(172,12,W1,1),(198,15,W2,-1),(233,12,W1,1),(276,18,W1,1),(279,12,W2,-1),(320,19,W2,1),(323,12,W1,-1),(337,14,W1,1),(368,22,W2,-1),(376,28,W1,1),(379,17,W2,-1),(-14,20,W2,1),(-34,27,W1,-1),(-39,16,W2,1),(-62,21,W1,1),(394,18,W2,1),(412,27,W1,-1),(418,15,W2,1),(440,20,W1,1)))
fish='<path d="M232 22Q262 10 304 15 322 17 338 22L356 13Q352 22 358 32L338 25Q318 32 286 32 254 32 232 22Z"/>'
bub=''.join(f'<circle class="bubble" style="animation-delay:-{d}s" cx="{x}" cy="{y}" r="{r}"/>' for x,y,r,d in((56,70,1.3,0),(59,60,.8,2),(132,58,1.1,3),(212,50,1.3,1),(278,62,1.1,4),(322,60,1.3,2.5),(370,56,1.1,5)))
CR=(238,23.4)
def crystal():
    x,y=CR;k=.5;pts=lambda a:'L'.join(f'{f(x+(p-190)*k)} {f(y+(q-15)*k)}' for p,q in a)
    G=[((190,6),(198,10.5),(190,10)),((198,10.5),(194.5,17),(190,10)),((198,10.5),(198,19.5),(194.5,17)),((198,19.5),(190,24),(194.5,17)),((190,24),(185.5,17),(194.5,17)),((190,24),(182,19.5),(185.5,17)),((182,19.5),(182,10.5),(185.5,17)),((182,10.5),(190,10),(185.5,17)),((182,10.5),(190,6),(190,10)),((190,10),(194.5,17),(185.5,17))]
    K=['#CFE6FF','#7FB6E6','#6A8FD6','#5967C0','#6E7FD0','#6FA4DC','#A8D4F0','#D6E8FB','#FFFFFF','#FF9478']
    return '<g opacity=".85">'+''.join(f'<path d="M{pts(p)}Z" fill="{q}"/>' for p,q in zip(G,K))+f'<path d="M{pts([(190,6),(198,10.5),(198,19.5),(190,24),(182,19.5),(182,10.5)])}Z" fill="none" stroke="#E8F2FF" stroke-width=".6"/></g>'
DEFS='<radialGradient id="g-w"><stop stop-color="#FFDc8a" stop-opacity=".3"/><stop offset="1" stop-color="#FFDc8a" stop-opacity="0"/></radialGradient><radialGradient id="g-c"><stop stop-color="#E6F4FF" stop-opacity=".42"/><stop offset=".4" stop-color="#A9C8FF" stop-opacity=".25"/><stop offset="1" stop-color="#A9C8FF" stop-opacity="0"/></radialGradient><linearGradient id="g-veil" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#060827" stop-opacity="0"/><stop offset="1" stop-color="#060827" stop-opacity=".6"/></linearGradient>'
ART=DEFS+f'<g fill="#0e1446" opacity=".45" transform="matrix(-1 0 0 1 372 2)">{fish}</g>'+back+hill+f'<circle class="pulse" cx="{CR[0]}" cy="{CR[1]}" r="17" fill="url(#g-c)"/>'+inner+crystal()+'<path d="M-300 22H680V100H-300Z" fill="url(#g-veil)"/>'+walls+bed+front+'<path d="M-300 60H680V122H-300Z" fill="url(#g-veil)"/>'+rocks+f'<g class="lamps">{"".join(glow)}</g>'+weeds+f'<g fill="none" stroke="#5f83bd" stroke-width=".5">{bub}</g>'
import re
ART=re.sub(r'(\.\d)00(?=\D)',r'\1',ART)
if __name__=='__main__':
    open('kz.html','w').write(f'<body style="margin:0;background:linear-gradient(#33529a,#24306f 60%,#1c1b52)"><svg width="1900" height="610" viewBox="0 0 380 122" style="display:block">{ART}</svg><svg width="318" viewBox="0 0 380 122" style="margin:20px">{ART.replace("g-","h-")}</svg>')
    print(len(ART))
