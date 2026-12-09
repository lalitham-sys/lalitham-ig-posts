"""Render a Lalitham PSC daily-question carousel (3 slides, 1080x1350).
Usage: python3 render.py post.json outdir
"""
import json, sys, os, html
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape

CSS = """
@font-face{font-family:NSM;src:url('file://@@D@@/NotoSansMalayalam-Regular.ttf');font-weight:400}
@font-face{font-family:NSM;src:url('file://@@D@@/NotoSansMalayalam-SemiBold.ttf');font-weight:600}
@font-face{font-family:NSM;src:url('file://@@D@@/NotoSansMalayalam-Bold.ttf');font-weight:700}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;font-family:NSM,sans-serif;color:#fff;overflow:hidden;
 background-color:#0e3557;
 background-image:
  radial-gradient(ellipse at 50% 35%,rgba(40,110,170,.35),rgba(0,0,0,0) 65%),
  linear-gradient(rgba(255,255,255,.07) 1px,transparent 1px),
  linear-gradient(90deg,rgba(255,255,255,.07) 1px,transparent 1px),
  linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),
  linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
 background-size:100% 100%,120px 120px,120px 120px,24px 24px,24px 24px;
 display:flex;flex-direction:column;padding:56px 72px 0}
.top{display:flex;justify-content:space-between;align-items:center}
.logo{background:#fff;border-radius:20px;padding:14px 28px;box-shadow:0 8px 24px rgba(0,0,0,.25)}
.logo img{height:84px;display:block}
.pg{font-weight:600;font-size:28px;color:#cfe0ef;letter-spacing:1px}
.badge{margin-top:40px;display:inline-flex;align-items:center;gap:14px;align-self:flex-start;
 background:#ff5a1f;color:#fff;font-weight:700;font-size:30px;padding:12px 28px;border-radius:999px}
.exam{margin-top:18px;font-size:28px;color:#ffb38f;font-weight:600}
.main{flex:1;min-height:0;padding:20px 0;display:flex;flex-direction:column;justify-content:center}
.q{font-weight:700;font-size:54px;line-height:1.5}
.opts{margin-top:40px;display:grid;gap:18px}
.o{display:flex;align-items:center;gap:26px;background:rgba(255,255,255,.08);
 border:2px solid rgba(255,255,255,.22);border-radius:22px;padding:16px 28px;font-size:40px;font-weight:400}
.o b{flex:none;width:58px;height:58px;border-radius:50%;background:#fff;color:#0e3557;
 display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:700}
.o.ok{background:rgba(34,197,94,.18);border-color:#4ade80;font-weight:700}
.o.ok b{background:#22c55e;color:#fff}
.o.dim{opacity:.45}
.ansl{font-size:34px;font-weight:600;color:#ffb38f}
.ans{margin-top:14px;font-size:84px;font-weight:700;line-height:1.3}
.ans span{color:#ff7a45}
.h{font-size:40px;font-weight:700;color:#ffb38f;margin-bottom:26px}
ul{list-style:none;display:grid;gap:22px}
li{position:relative;padding-left:44px;font-size:36px;line-height:1.55}
li:before{content:'';position:absolute;left:4px;top:22px;width:18px;height:18px;border-radius:5px;background:#ff5a1f}
.src{margin-top:30px;border-left:6px solid #ff5a1f;background:rgba(255,255,255,.07);border-radius:0 16px 16px 0;
 padding:18px 26px;font-size:28px;line-height:1.5;color:#dbe7f2}
.src b{color:#fff}
.foot{flex:none;margin:0 -72px;padding:26px 72px;background:#ff5a1f;display:flex;justify-content:space-between;align-items:center;
 font-size:30px;font-weight:700}
.foot .s{font-weight:400;font-size:28px}
"""

def page(body, idx, total):
    return f"""<html><head><meta charset='utf-8'><style>{CSS.replace('@@D@@', HERE)}</style></head><body>
<div class='top'><div class='logo'><img src='file://{HERE}/logo.png'></div><div class='pg'>{idx} / {total}</div></div>
{body}
<div class='foot'><span>www.lalithampublications.com</span><span class='s'>{'സ്വൈപ്പ് ചെയ്യൂ →' if idx < total else 'Save &amp; Share ✓'}</span></div>
</body></html>"""

def opts_html(p, mode):
    out = []
    for i, t in enumerate(p['options']):
        L = 'ABCD'[i]
        cls = '' if mode == 'q' else ('ok' if L == p['answer'] else 'dim')
        out.append(f"<div class='o {cls}'><b>{L}</b><span>{E(t)}</span></div>")
    return "<div class='opts'>" + ''.join(out) + "</div>"

def slides(p):
    badge = f"<div class='badge'>ഇന്നത്തെ PSC ചോദ്യം · Day {E(str(p['day']))}</div>"
    exam = f"<div class='exam'>മുൻവർഷ ചോദ്യം: {E(p['exam'])}</div>"
    s1 = badge + exam + f"<div class='main'><div class='q'>{E(p['question'])}</div>{opts_html(p,'q')}</div>"
    ai = 'ABCD'.index(p['answer'])
    s2 = badge + f"<div class='main'><div class='ansl'>ശരിയുത്തരം</div><div class='ans'><span>{p['answer']})</span> {E(p['options'][ai])}</div>{opts_html(p,'a')}</div>"
    pts = ''.join(f"<li>{E(x)}</li>" for x in p['explanation'])
    s3 = badge + f"<div class='main'><div class='h'>വിശദീകരണം</div><ul>{pts}</ul><div class='src'><b>അവലംബം:</b> {E(p['source'])}</div></div>"
    return [s1, s2, s3]

def main(src, outdir):
    p = json.load(open(src, encoding='utf-8')); outdir = os.path.abspath(outdir)
    os.makedirs(outdir, exist_ok=True)
    ss = slides(p)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(ss, 1):
            f = os.path.join(outdir, f"tmp{i}.html"); open(f, 'w', encoding='utf-8').write(page(s, i, len(ss)))
            pg.goto('file://' + f); pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(outdir, f"slide{i}.jpg"), type='jpeg', quality=92)
            os.remove(f)
        b.close()

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
