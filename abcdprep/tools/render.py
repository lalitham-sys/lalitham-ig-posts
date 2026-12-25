"""ABCD Prep handwritten-note carousel (5 slides, 1080x1350): 4 content pages + follow page.
Usage: python3 render.py post.json outdir      Exits 1 and prints problems if any text overflows or wraps.
post.json: {"day":1,"subject":"...","source":"...","pages":[4 x {"title","sub","small":false,"items":[...]}]}
items: {"n":"17","t":"...","s":"...","star":true,"circle":true} | {"box":"text [[red]] ==highlight== \\n","star":true}
       | {"from":["label","7"],"to":["6","label"]}   Set "small":true on a page with six or more dense items.
"""
import json,sys,os,re,html
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); L='file://'+HERE+'/logo.png'; E=html.escape
CSS=open(HERE+'/font.css').read().replace('@@D@@','file://'+HERE)+"""
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:Chilanka;color:#24272d;background:#fff radial-gradient(circle,#a3a9b2 1.6px,transparent 2.1px) 0 0/36px 36px}
#ink{position:absolute;inset:0;z-index:0}.w{position:absolute;z-index:1}
.logo{left:64px;top:44px;height:96px}.sb{right:64px;top:66px;font-size:36px;color:#0b7a45}
.url{left:64px;bottom:34px;font-size:36px;color:#1b3fae;-webkit-text-stroke:.7px}.pg{right:64px;bottom:34px;font-size:36px;color:#d3202f}
.m{left:64px;right:56px;top:172px;bottom:112px;display:flex;flex-direction:column}
h1{font-weight:400;font-size:86px;line-height:1.3;color:#1b3fae;-webkit-text-stroke:2.4px;align-self:flex-start;white-space:nowrap}
.k{font-size:42px;color:#0b7a45;margin-top:26px;line-height:1.4;-webkit-text-stroke:.8px}
.b{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:space-evenly}
.r{display:flex;align-items:center;gap:30px}.n{flex:none;width:186px;text-align:center}.n span{white-space:nowrap;display:inline-block;padding:2px 8px;font-size:52px;line-height:1.25;color:#d3202f;-webkit-text-stroke:1.6px}
.t{flex:1;min-width:0}.t p{font-size:47px;line-height:1.3;color:#1b3fae;-webkit-text-stroke:1.3px}.t small,.bx,.big,.k,.nt,.sb,.url,.pg,.ln{text-shadow:0 0 5px #fff,0 0 5px #fff,0 0 5px #fff,0 0 3px #fff}[data-a=hl]{text-shadow:none}.logo{background:#fff}.t small,.bx{-webkit-text-stroke:.6px}.t small{display:block;font-size:38px;line-height:1.35}
.st{flex:none;width:62px;height:62px}.g{color:#0b7a45}.rd{color:#d3202f}.bl{color:#1b3fae}
.big{display:flex;align-items:center;justify-content:center;gap:40px;font-size:44px}.big b{font-weight:400;font-size:150px;line-height:1.1;color:#d3202f;-webkit-text-stroke:4px;padding:0 26px}
.ln{font-size:46px;line-height:1.45}.ln span{-webkit-text-stroke:1.2px}.bx{padding:22px 30px;font-size:44px;line-height:1.45}
.q .r{gap:14px}.q .n{width:84px}.q .t p{font-size:44px}.q .t small{font-size:35px}.q .bx{padding:14px 26px;font-size:40px}
.nt{font-size:24px;line-height:1.4;display:flex;gap:30px;align-items:center}.nt .st{width:40px;height:40px}.nt i{font-style:normal;white-space:nowrap;font-size:32px;color:#d3202f;margin-left:-20px}"""
JS=r"""()=>{const s=document.getElementById('ink'),rc=rough.svg(s);let i=3;
document.querySelectorAll('[data-a]').forEach(e=>{const a=e.dataset.a,b=e.getBoundingClientRect(),x=b.x,y=b.y,w=b.width,h=b.height,o={seed:++i,strokeWidth:4,roughness:1.6,bowing:1.5};
const R='#d3202f',G='#0b7a45';let n=[];
if(a=='ul')n=[rc.line(x,y+h+2,x+w,y+h-2,{...o,stroke:R})];
if(a=='circle')n=[rc.ellipse(x+w/2,y+h/2-2,w+26,h+14,{...o,stroke:G})];
if(a=='box')n=[rc.rectangle(x,y,w,h,{...o,stroke:G})];
if(a=='hl')n=[rc.line(x-4,y+h*.55,x+w+4,y+h*.53,{...o,stroke:'#ffe14a',strokeWidth:h*.52,roughness:.8,disableMultiStroke:true})];
if(a=='arrow')n=[rc.line(x,y+h/2,x+w,y+h/2,{...o,stroke:'#24272d'}),rc.linearPath([[x+w-28,y+h/2-22],[x+w,y+h/2],[x+w-28,y+h/2+22]],{...o,stroke:'#24272d'})];
if(a=='star'){const p=[];for(let k=0;k<10;k++){const r=(k%2?.2:.48)*w,t=-Math.PI/2+k*Math.PI/5;p.push([x+w/2+r*Math.cos(t),y+h/2+r*Math.sin(t)])}n=[rc.polygon(p,{...o,stroke:R,strokeWidth:3,roughness:1,fill:R,fillStyle:'solid'})]}
n.forEach(q=>a=='hl'?s.prepend(q):s.append(q))});
return [...document.querySelectorAll('.m,.b,.r,.t,p,small,h1,.k,.nt')].filter(e=>e.scrollWidth>e.clientWidth+3||(e.matches('.m,.b')&&e.scrollHeight>e.clientHeight+3)).map(e=>e.className+e.innerText.slice(0,20)).concat([...document.querySelectorAll('small,p')].filter(e=>e.offsetHeight>75).map(e=>'WRAP '+e.innerText))}"""
END=f"""<div class=b style='justify-content:center;gap:52px;align-items:center;text-align:center'><img src='{L}' style='width:860px;background:#fff'><div style='font-size:66px;line-height:1.45;color:#1b3fae;-webkit-text-stroke:1.8px'>കൂടുതൽ PSC<br>പഠനക്കുറിപ്പുകൾക്ക്<br><span data-a=ul style='color:#d3202f'>ഫോളോ ചെയ്യൂ</span></div>
<div data-a=box style='font-size:52px;padding:18px 44px;color:#0b7a45;-webkit-text-stroke:1.3px'>@abcdprep</div><div style='font-size:42px;line-height:1.6'>ദിവസവും പുതിയ PSC പഠനക്കുറിപ്പുകൾ<br>പഠിക്കാൻ <span data-a=hl>സേവ്</span> ചെയ്യൂ, കൂട്ടുകാർക്ക് <span data-a=hl>ഷെയർ</span> ചെയ്യൂ</div></div>"""
S="<span class=st data-a=star></span>"
def mk(t):
    t=E(t).replace('\n','<br>'); t=re.sub(r'\[\[(.+?)\]\]',r'<span class=rd>\1</span>',t)
    return re.sub(r'==(.+?)==',r"<span class=bl style='-webkit-text-stroke:1.2px' data-a=hl>\1</span>",t)
def item(i):
    st=S if i.get('star') else ''
    if 'box' in i: return f"<div class='bx r' data-a=box><div class=t>{mk(i['box'])}</div>{st}</div>"
    if 'from' in i:
        (a,x),(y,b)=i['from'],i['to']
        return f"<div class=big><span>{E(a)}</span><b>{E(x)}</b><span data-a=arrow style='width:130px;height:60px'></span><b data-a=circle>{E(y)}</b><span>{E(b)}</span></div>"
    n=f"<div class=n><span data-a={'circle' if i.get('circle') else 'none'}>{E(i['n'])}</span></div>" if i.get('n') else ''
    return f"<div class=r>{n}<div class=t><p><span {'data-a=hl' if st else ''}>{E(i['t'])}</span></p><small>{E(i['s'])}</small></div>{st}</div>"
def content(pg,src):
    return (f"<h1 data-a=ul>{E(pg['title'])}</h1><div class=k>{E(pg['sub'])}</div><div class='b {'q' if pg.get('small') else ''}'>{''.join(map(item,pg['items']))}</div>"
            f"<div class=nt>{S}<i>വളരെ പ്രധാനം</i><span>{E('അവലംബം: '+src) if src else ''}</span></div>")
def main(src,out):
    p=json.load(open(src,encoding='utf-8')); out=os.path.abspath(out); os.makedirs(out,exist_ok=True); bad=0
    assert len(p['pages'])==4,'need exactly 4 content pages'
    pages=[content(g,p['source'] if k==3 else '') for k,g in enumerate(p['pages'])]+[END]
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport={'width':1080,'height':1350})
        for n,c in enumerate(pages,1):
            hd='' if n==5 else f"<img class='w logo' src='{L}'><div class='w sb'>{E(p['subject'])}</div>"
            f=out+'/tmp.html'; open(f,'w',encoding='utf-8').write(f"<!DOCTYPE html><meta charset=utf-8><style>{CSS}</style><script src='file://{HERE}/rough.js'></script><body><svg id=ink width=1080 height=1350></svg>{hd}<div class='w m'>{c}</div><div class='w url'>www.abcdprep.shop</div><div class='w pg'>{n}/5</div>")
            g.goto('file://'+f); g.evaluate('document.fonts.ready'); g.wait_for_timeout(400)
            r=g.evaluate(JS); print(f'slide{n}:',r or 'ok'); bad|=bool(r)
            g.screenshot(path=f'{out}/slide{n}.jpg',type='jpeg',quality=93); os.remove(f)
        b.close()
    sys.exit(1 if bad else 0)
if __name__=='__main__': main(*sys.argv[1:3])
