#!/usr/bin/env python3
"""Step 7 of the Wrapped: check the cards and export them.

The HTML must hold one <section class="card"> per card, each 1080x1920 px.
Decorative elements (shapes, blobs, background figures) carry the attribute data-decor.

  export_cards.py cards.html --check          layout check only, prints problems as JSON
  export_cards.py cards.html --out-dir out    check, then PNG per card, contact sheet and PDF

Uses a Chromium browser in headless mode (Chrome, Edge, Brave, Chromium). Nothing is uploaded.
"""
import argparse
import html as htmllib
import json
import os
import re
import subprocess
import sys

import common

W, H, SAFE = 1080, 1920, 48

RUNTIME = r"""
<style id="wrapped-runtime-style">
html.wr-single,html.wr-single body{margin:0!important;padding:0!important;background:#000!important;overflow:hidden!important;display:block!important}
html.wr-single section.card{margin:0!important;position:absolute!important;left:0!important;top:0!important;transform:none!important}
</style>
<script id="wrapped-runtime">
(function(){
  var q=new URLSearchParams(location.search),cards=[].slice.call(document.querySelectorAll('section.card'));
  var c=parseInt(q.get('c')||'0',10);
  if(c){document.documentElement.classList.add('wr-single');cards.forEach(function(s,i){if(i!==c-1)s.style.display='none';});}
  if(!q.has('check'))return;
  var SAFE=__SAFE__,out=[];
  function textRect(el){
    var r=null;
    [].forEach.call(el.childNodes,function(n){
      if(n.nodeType!==3||!n.textContent.trim())return;
      var g=document.createRange();g.selectNodeContents(n);
      [].forEach.call(g.getClientRects(),function(b){
        if(!b.width||!b.height)return;
        r=r?{left:Math.min(r.left,b.left),top:Math.min(r.top,b.top),right:Math.max(r.right,b.right),bottom:Math.max(r.bottom,b.bottom)}
           :{left:b.left,top:b.top,right:b.right,bottom:b.bottom};
      });
    });
    return r;
  }
  function hit(a,b,m){return Math.min(a.right,b.right)-Math.max(a.left,b.left)>m&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>m;}
  function label(el){return (el.textContent||'').trim().replace(/\s+/g,' ').slice(0,60);}
  cards.forEach(function(card,i){
    if(c&&i!==c-1)return;
    var R=card.getBoundingClientRect(),n=i+1,items=[];
    if(Math.round(R.width)!==__W__||Math.round(R.height)!==__H__)out.push({card:n,problem:'card size is '+Math.round(R.width)+'x'+Math.round(R.height)+', expected __W__x__H__'});
    [].forEach.call(card.querySelectorAll('*'),function(el){
      if(el.closest('[data-decor]'))return;
      var cs=getComputedStyle(el);
      if(cs.visibility==='hidden'||cs.display==='none'||parseFloat(cs.opacity)===0)return;
      var r=textRect(el);if(!r)return;
      var fs=parseFloat(cs.fontSize)*0.2;
      items.push({el:el,r:r,ink:{left:r.left,right:r.right,top:r.top+fs,bottom:r.bottom-fs}});
      if(r.left<R.left-1||r.right>R.right+1||r.top<R.top-1||r.bottom>R.bottom+1)out.push({card:n,problem:'text is cut off by the card edge',text:label(el)});
      else if(r.left<R.left+SAFE-1||r.right>R.right-SAFE+1||r.top<R.top+SAFE-1||r.bottom>R.bottom-SAFE+1)out.push({card:n,problem:'text is inside the '+SAFE+'px safe margin',text:label(el)});
      if(parseFloat(cs.fontSize)<22)out.push({card:n,problem:'text smaller than 22px ('+cs.fontSize+') is hard to read on a phone',text:label(el)});
    });
    for(var a=0;a<items.length;a++)for(var b=a+1;b<items.length;b++){
      var x=items[a],y=items[b];
      if(x.el.contains(y.el)||y.el.contains(x.el))continue;
      if(hit(x.ink,y.ink,3))out.push({card:n,problem:'two texts overlap',text:label(x.el)+' | '+label(y.el)});
    }
    [].forEach.call(card.querySelectorAll('[data-decor]'),function(d){
      var dr=d.getBoundingClientRect();
      items.forEach(function(x){if(hit(x.ink,dr,6))out.push({card:n,warning:'text sits on a decoration: look at the screenshot and check it is readable',text:label(x.el)});});
    });
    if(!items.length)out.push({card:n,problem:'card has no text'});
  });
  var pre=document.createElement('pre');pre.id='wrapped-check';
  pre.textContent=JSON.stringify({cards:cards.length,findings:out});
  document.body.appendChild(pre);
})();
</script>
""".replace("__SAFE__", str(SAFE)).replace("__W__", str(W)).replace("__H__", str(H))


def run(chrome, args, timeout=90):
    return subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                           "--force-device-scale-factor=1"] + args, capture_output=True, text=True, timeout=timeout)


def url(path, query=""):
    from pathlib import Path
    return Path(path).resolve().as_uri() + (("?" + query) if query else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("html")
    ap.add_argument("--out-dir")
    ap.add_argument("--check", action="store_true", help="only run the layout check")
    ap.add_argument("--name", default="wrapped", help="base name of the PDF")
    a = ap.parse_args()
    chrome = common.find_chrome()
    if not chrome:
        print(json.dumps({"error": "no Chromium browser found (Chrome, Edge, Brave, Chromium)",
                          "fallback": "open the HTML in any browser and use Print > Save as PDF, or screenshot each card"}))
        sys.exit(2)
    src = open(a.html, encoding="utf-8").read()
    n_cards = len(re.findall(r"<section[^>]*class=[\"'][^\"']*\bcard\b", src))
    if not n_cards:
        print(json.dumps({"error": "no <section class=\"card\"> found in " + a.html}))
        sys.exit(1)
    work = os.path.join(os.path.dirname(os.path.abspath(a.html)), ".wrapped-export.html")
    body_end = src.lower().rfind("</body>")
    open(work, "w", encoding="utf-8").write(src[:body_end] + RUNTIME + src[body_end:] if body_end >= 0 else src + RUNTIME)
    try:
        check = {"cards": n_cards, "findings": []}
        for i in range(1, n_cards + 1):
            r = run(chrome, ["--window-size=%d,%d" % (W, H), "--virtual-time-budget=1200", "--dump-dom", url(work, "check=1&c=%d" % i)])
            m = re.search(r'<pre id="wrapped-check">(.*?)</pre>', r.stdout, re.S)
            if m:
                check["findings"] += json.loads(htmllib.unescape(m.group(1)))["findings"]
            else:
                check["findings"].append({"card": i, "problem": "layout check did not run"})
        problems = [f for f in check["findings"] if "problem" in f]
        warnings = [f for f in check["findings"] if "warning" in f]
        result = {"cards": check["cards"], "problems": problems, "warnings": warnings}
        if a.check or not a.out_dir:
            print(json.dumps(result, indent=1, ensure_ascii=False))
            sys.exit(1 if problems else 0)
        png_dir = os.path.join(a.out_dir, "png")
        os.makedirs(png_dir, exist_ok=True)
        pngs = []
        for i in range(1, n_cards + 1):
            p = os.path.abspath(os.path.join(png_dir, "card-%02d.png" % i))
            run(chrome, ["--window-size=%d,%d" % (W, H), "--virtual-time-budget=1200", "--screenshot=" + p, url(work, "c=%d" % i)])
            if os.path.exists(p):
                pngs.append(p)
        cols = 4 if n_cards > 6 else 3
        rows = -(-len(pngs) // cols)
        sheet_html = os.path.join(a.out_dir, ".sheet.html")
        open(sheet_html, "w").write(
            "<!doctype html><meta charset=utf-8><style>*{margin:0}body{background:#222;display:grid;grid-template-columns:repeat(%d,270px);gap:10px;padding:10px}"
            "img{width:270px;height:480px;display:block}</style>" % cols
            + "".join('<img src="png/%s">' % os.path.basename(p) for p in pngs))
        sheet = os.path.abspath(os.path.join(a.out_dir, "contact-sheet.png"))
        run(chrome, ["--window-size=%d,%d" % (cols * 280 + 10, rows * 490 + 10), "--screenshot=" + sheet, url(sheet_html)])
        pdf_html = os.path.join(a.out_dir, ".pdf.html")
        open(pdf_html, "w").write(
            "<!doctype html><meta charset=utf-8><style>@page{size:%dpx %dpx;margin:0}*{margin:0;padding:0}"
            "img{display:block;width:%dpx;height:%dpx;page-break-after:always}</style>" % (W, H, W, H)
            + "".join('<img src="png/%s">' % os.path.basename(p) for p in pngs))
        pdf = os.path.abspath(os.path.join(a.out_dir, a.name + ".pdf"))
        run(chrome, ["--no-pdf-header-footer", "--print-to-pdf=" + pdf, url(pdf_html)])
        for f in (sheet_html, pdf_html):
            os.remove(f)
        result.update({"png": pngs, "contact_sheet": sheet if os.path.exists(sheet) else None,
                       "pdf": pdf if os.path.exists(pdf) else None})
        print(json.dumps(result, indent=1, ensure_ascii=False))
    finally:
        if os.path.exists(work):
            os.remove(work)


if __name__ == "__main__":
    main()
