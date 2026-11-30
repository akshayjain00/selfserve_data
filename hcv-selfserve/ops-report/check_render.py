#!/usr/bin/env python3
"""Measure the rendered page in headless Chrome (blind check F2, D-030).

    python3 check_render.py PAGE.html

At 390px and 1280px wide (inside an iframe, because headless Chrome will not
open a window narrower than 500px) it reports:
  - page overflow: document wider than the viewport, or elements past its edge
    outside a horizontal-scroll container;
  - outcome-bar proportions: each segment's drawn width against its count's
    share of the bar (2px gaps allowed);
  - labels wider than their segment (clipped text).
Exit 1 if any check fails.
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys
import tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TOL_PX = 2.5

PROBE = r"""<!doctype html><html><body style="margin:0">
<iframe id="f" src="%s" style="width:%dpx;height:2000px;border:0"></iframe>
<script>document.getElementById('f').onload=()=>{
const d=document.getElementById('f').contentDocument, W=d.documentElement.clientWidth, out=[];
out.push('docW='+d.documentElement.scrollWidth+' W='+W);
d.querySelectorAll('body *').forEach(el=>{const r=el.getBoundingClientRect();
 if(r.width&&r.right>W+1&&!el.closest('.scroll'))out.push('OVERFLOW '+el.tagName+'.'+el.className);});
let worst=0;
d.querySelectorAll('.pane').forEach(p=>p.style.display='block');
d.querySelectorAll('.obb').forEach(b=>{const segs=[...b.children];
 const tot=segs.reduce((a,s)=>a+parseFloat(s.style.flexGrow||s.style.flex),0);
 const avail=b.getBoundingClientRect().width-2*(segs.length-1);
 segs.forEach(s=>{const n=parseFloat(s.style.flexGrow||s.style.flex);
  const err=Math.abs(s.getBoundingClientRect().width-avail*n/tot); worst=Math.max(worst,err);
  if(err>%s)out.push('DISPROPORTION '+err.toFixed(1)+'px '+s.title);
  const sp=s.querySelector('span'); if(sp&&getComputedStyle(sp).display!=='none'){
   const r=document.createRange(); r.selectNodeContents(sp);
   if(r.getBoundingClientRect().width>s.getBoundingClientRect().width)out.push('CLIPPED '+s.title);}});});
out.push('worst segment error '+worst.toFixed(2)+'px');
const p=document.createElement('pre');p.id='OUT';p.textContent=out.join('\n');document.body.appendChild(p);};
</script></body></html>"""


def main() -> int:
    page = pathlib.Path(sys.argv[1]).resolve()
    bad = False
    for w in (390, 1280):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
            f.write(PROBE % (page.as_uri(), w, TOL_PX))
        dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu",
                              "--allow-file-access-from-files", f"--window-size={w + 40},900",
                              "--virtual-time-budget=5000", "--dump-dom",
                              pathlib.Path(f.name).as_uri()],
                             capture_output=True, text=True).stdout
        m = re.search(r'<pre id="OUT">(.*?)</pre>', dom, re.S)
        text = m.group(1) if m else "NO OUTPUT"
        lines = text.splitlines()
        head = lines[0] if lines else ""
        fails = [x for x in lines if x.startswith(("OVERFLOW", "DISPROPORTION", "CLIPPED"))]
        dw = re.match(r"docW=(\d+) W=(\d+)", head)
        if not dw or dw.group(1) != dw.group(2) or fails or text == "NO OUTPUT":
            bad = True
        print(f"[{w}px] {head} · {lines[-1] if lines else ''} · {len(fails)} failure(s)")
        for x in fails[:10]:
            print("   ", x)
    print("FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
