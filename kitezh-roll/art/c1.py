from base import *
# 1. Светлояр: число = глубина. 100 – поверхность, 1 – дно с затонувшим городом
DEEP,MID,SUN='#06313F','#1C8C9A','#FF6A3D'
cols=tonal('#0B5566','#2FA9B2','#D6F5EE')
def G(s,**k): return gem(s,cols,'#FF8A5C','#F4FFFC',num='#06313F',**k)
def dome(x,w,h,base,f): 
    r=w/2;return f'<path d="M{x-r*.7} {base}V{base-h*.45}h{r*1.4}V{base}Z M{x} {base-h}C{x+r*.1} {base-h*.82} {x+r*1.15} {base-h*.78} {x+r} {base-h*.58}Q{x+r*.9} {base-h*.47} {x+r*.6} {base-h*.44}H{x-r*.6}Q{x-r*.9} {base-h*.47} {x-r} {base-h*.58}C{x-r*1.15} {base-h*.78} {x-r*.1} {base-h*.82} {x} {base-h}Z" fill="{f}"/><path d="M{x} {base-h-9}v10M{x-3.5} {base-h-5.5}h7" stroke="{f}" stroke-width="1.6"/>'
def city(W,H,f,k=1,win=True):
    s=''.join(dome(x*k,w*k,h*k,H,f) for x,w,h in [(30,34,62),(74,44,92),(128,60,128),(182,42,88),(226,32,64),(276,50,104),(330,40,74),(366,30,54)])
    s+=f'<path d="M0 {H}V{H-26*k}H{W}V{H}Z" fill="{f}"/>'
    if win: s+=''.join(f'<rect x="{x*k-2}" y="{H-h*k*.36}" width="4" height="9" rx="2" fill="#FFD9A0"/>' for x,h in [(74,92),(120,128),(136,128),(182,88),(276,104),(330,74)])
    return s
top=112;H=598;Y=lambda v: top+22+(100-v)*(H-top-104)/99
rows=''
for i,(n,v,ch) in enumerate(PL):
    cls='b' if i==0 else 'w' if i==5 else ''
    t={0:'Достойнейший китежанин',5:'Подзаборный, проклятие, удушение'}.get(i)
    sub=t or ', '.join(ch)
    rows+=f'<div class="r {cls}" style="top:{Y(v)-20:.0f}px"><i></i><div><b>{n}</b>'+(f'<small>{sub}</small>' if sub else '')+f'</div><em>{v}</em></div>'
tk=''.join(f'<span class="tk" style="top:{Y(v)-9:.0f}px">{v}</span>' for v in (75,50))
wave=lambda w,y,a,n,H:'M0 %g'%y+''.join(f'q{w/n/4:g} {-a} {w/n/2:g} 0t{w/n/2:g} 0' for _ in range(n))+f'V{H}H0Z'
panel=f'''<div class="p1"><svg aria-hidden="true" width="380" height="598" viewBox="0 0 380 598" style="position:absolute;inset:0"><defs><linearGradient id="wt" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#35B3B8"/><stop offset=".35" stop-color="#14788A"/><stop offset="1" stop-color="#052734"/></linearGradient></defs>
<path d="{wave(380,top,7,5,598)}" fill="url(#wt)"/><g>{city(380,598,"#021A24",.95,False)}</g><path d="M274 560v12M232 566v10M328 566v10" stroke="#FFD9A0" stroke-width="5" stroke-linecap="round"/></svg>
<div class="hd">{G(36)}<b>Китеж Roll</b><span>эфир</span></div><div class="tb"><button type="button" class="on">Эфир</button><button type="button">Месяц</button></div>{tk}{rows}</div>'''
def card(cls,what,who,sub,v):
    lv=76-76*v/100 if v is not None else 0
    g=f'<div class="ga"><svg aria-hidden="true" width="76" height="76" viewBox="0 0 76 76" style="position:absolute;inset:0"><path d="{wave(76,max(6,lv),4,2,76)}" fill="{"#FF6A3D" if cls=="b" else "#1C8C9A"}"/></svg><b>{v}</b></div>'
    return f'<div class="c1 {cls}"><div class="tx"><span>{what}</span><b>{who}</b>'+(f'<small>{sub}</small>' if sub else '')+f'</div>{g}</div>'
cards=card('b','Достойнейший китежанин','ladoga_kot','',97)+card('','Подзаборный китежанин','gusli_bro','',3)+card('','Roll','svetloyar','из 100',81)+card('k','Проклятие','domovoy → gusli_bro','дальше максимум 40',3)
cat=f'''<svg aria-hidden="true" width="300" height="200" viewBox="0 0 300 200" style="position:absolute;inset:0"><rect width="300" height="200" fill="#DDF5EF"/><path d="{wave(300,92,5,4,200)}" fill="#14788A"/><path d="{wave(300,132,5,3,200)}" fill="#0B5566"/><g transform="translate(0 0)">{city(300,200,'#052734',.79)}</g></svg><div style="position:absolute;left:24px;top:22px">{G(96)}</div><b style="position:absolute;left:134px;top:26px;font:700 30px/30px 'Alegreya Sans SC';color:#06313F">Китеж<br>Roll</b>'''
css='''.p1,.p1 *{font-family:'Alegreya Sans',sans-serif}.p1 em,.ga b,.c1 small{font-feature-settings:'lnum'}.p1{position:absolute;inset:0;background:#DDF5EF;color:#fff}
.hd{position:relative;display:flex;align-items:center;gap:10px;padding:12px 16px 0;color:#06313F}.hd b{font:700 25px/1 'Alegreya Sans SC'}.hd span{margin-left:auto;font-size:16px;font-weight:700;color:#B23A12}
.tb{position:relative;display:flex;gap:18px;padding:6px 16px}.tb button{border:0;background:none;padding:6px 0;font-size:17px;font-weight:700;color:#2C6472;border-bottom:3px solid transparent}.tb .on{color:#06313F;border-color:#FF6A3D}
.tk{position:absolute;right:16px;font-size:14px;color:#A9DDE0;display:none}
.r{position:absolute;left:0;right:16px;display:flex;align-items:center;gap:12px;min-height:40px}.r i{width:34px;height:2px;background:#8FD6D6;flex:none;position:relative}.r i::after{content:'';position:absolute;right:-5px;top:-4px;width:10px;height:10px;border-radius:50%;background:#E6FFFB}
.r div{flex:1;margin-left:4px}.r b{display:block;font-size:20px;line-height:22px;font-weight:700}.r small{display:block;font-size:15px;line-height:17px;color:#C9F1EE}.r em{font:700 30px/1 'Alegreya Sans';font-style:normal}
.r.b i::after{width:18px;height:18px;top:-8px;right:-9px;background:#FF6A3D;box-shadow:0 0 0 3px #fff}.r.b small{color:#fff}.r.b em{font-size:40px}.r.w i::after{background:#FFD9A0}.r.w small{color:#FFD9A0}
.c1{display:flex;background:#E4F7F2;color:#06313F;border-radius:38px 6px 6px 38px;height:76px;overflow:hidden;font-family:'Alegreya Sans'}.c1 .tx{flex:1;padding:0 12px 0 26px;display:flex;flex-direction:column;justify-content:center}.c1 span{font-size:16px;line-height:18px;font-weight:500}.c1 .tx b{font-size:22px;line-height:24px;font-weight:700}.c1 small{font-size:15px;line-height:17px;color:#2C6472}
.ga{width:76px;position:relative;background:#BFE6E2;display:flex;align-items:center;justify-content:center}.ga b{position:relative;font-size:34px;font-weight:700;color:#06313F}.c1.k{background:#06313F;color:#fff}.c1.k small{color:#A9DDE0}.c1.k .ga{background:#0B5566}.c1.k .ga b{color:#fff}'''
emit('GameLake','Светлояр',*board('1. Светлояр',css,'family=Alegreya+Sans:wght@500;700&amp;family=Alegreya+Sans+SC:wght@700',panel,cards,cat,logos(G(160),G(48),G(24))))
