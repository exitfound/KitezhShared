"""Картинки расширения для консоли Twitch в стиле «Светлояр с лавандой»."""
import sys,json,os
D=os.path.abspath(sys.argv[1]);H=os.path.dirname(os.path.abspath(__file__));S=H+'/build';os.makedirs(S+'/cv/project',exist_ok=True);os.makedirs(S+'/prev',exist_ok=True);os.chdir(H)
import d
P='file://'+os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'extension')
fonts=open(H+'/ff.css').read().replace('url(fonts/','url('+P+'/fonts/')
def page(n,b): open(f'{S}/{n}.html','w').write(f'<!doctype html><meta charset=utf-8><style>{fonts}body{{margin:0;overflow:hidden}}</style>{b}')
logo=f'<div style="position:relative;width:100px;height:100px"><svg width="100" height="100" viewBox="0 0 100 100" style="position:absolute;left:0;top:0"><rect width="100" height="100" fill="#E8E1FB"/><path d="{d.wave(100,58,5,2,100)}" fill="#4A78B8"/><path d="{d.wave(100,78,5,2,100)}" fill="#2A2A70"/></svg><div style="position:absolute;left:4px;top:4px">{d.G(92)}</div></div>'
page('i1',logo);page('i5','<div style="zoom:5.12">'+logo+'</div>')
import city,re
art=re.sub(r'<g fill="none" stroke="#5f83bd".*?</g>','',city.ART).replace('opacity=".45" transform="matrix','opacity=".22" transform="matrix')
rays=''.join(f'<i style="position:absolute;top:0;height:128px;left:{l}px;width:{wd}px;transform-origin:top;transform:skewX({k}deg);background:linear-gradient(90deg,transparent,#bfe4fb 30%,#bfe4fb 70%,transparent);-webkit-mask-image:linear-gradient(rgba(0,0,0,{o}),rgba(0,0,0,.2) 40%,transparent)"></i>' for l,wd,k,o in((14,30,-12,.5),(74,44,-6,.55),(146,18,0,.45),(196,40,6,.55),(258,22,11,.45)))
page('i2',d.G(24))
page('i3',f'''<div style="position:relative;width:300px;height:200px;overflow:hidden;background:linear-gradient(#8cc7e6,#3d73ad 14%,#2b5797 32%,#1b3475 52%,#0e1748 72%,#070926 88%,#04051a)">{rays}
<svg width="300" height="200" viewBox="0 0 380 122" preserveAspectRatio="xMidYMax meet" style="position:absolute;left:0;top:0">{art}</svg>
<div style="position:absolute;left:22px;top:20px">{d.G(88)}</div>
<b style="position:absolute;left:122px;top:30px;font:700 35px/34px 'Alegreya Sans SC';color:#fff;text-shadow:0 1px 5px #0f2c5c">Китеж<br>Roll</b></div>''')
fr=lambda q,x,y=42:f'<iframe src="{P}/panel.html?demo={q}" style="position:absolute;left:{x}px;top:{y}px;border:0;width:318px;height:552px;zoom:1.21;border-radius:10px;box-shadow:0 10px 40px #12123a88"></iframe>'
back=f'''<div style="position:relative;width:1024px;height:768px;background:#CFC3F3"><svg width="1024" height="768" viewBox="0 0 1024 768" style="position:absolute;left:0;top:0"><path d="{d.wave(1024,430,12,4,768)}" fill="#4A78B8"/><path d="{d.wave(1024,560,14,4,768)}" fill="#2A3A86"/><g transform="translate(0 438)">{d.city(1024,330,'#1C1B52',2.7)}</g></svg>'''
page('i4',back+fr("1&me=velesmir",88)+fr("1&me=velesmir&tab=me",440)+'</div>')
# Картинки с подписями по-английски, на них ссылается инструкция для проверяющих Twitch
cap=lambda x,t:f'<b style="position:absolute;left:{x}px;top:14px;width:385px;text-align:center;font:700 23px/30px \'Alegreya Sans\';color:#221d52">{t}</b>'
def guide(n,a,b): page(n,back+cap(106,a[1])+cap(532,b[1])+fr(a[0],88,48)+fr(b[0],440,48)+'</div>')
guide('i6',('1&me=velesmir','“Game” tab during a stream'),('1&me=velesmir&hint=svetloyar','A tapped player: effects explained'))
guide('i7',('1&me=velesmir&tab=hist','“History”: the viewer’s own events'),('off&tab=sum','“Results” after the stream'))
J=[('i1',100,100,'logo-100x100'),('i5',512,512,'logo-512'),('i2',24,24,'taskbar-24x24'),('i3',300,200,'discovery-300x200'),('i4',1024,768,'screenshot-1024x768'),('i6',1024,768,'review-game'),('i7',1024,768,'review-history-results')]
json.dump([dict(url=f'file://{S}/{n}.html',w=w,h=h,t=n=='i2',out=f'{D}/{o}.png') for n,w,h,o in J],open(S+'/j6.json','w'))
