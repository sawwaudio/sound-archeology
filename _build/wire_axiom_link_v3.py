#!/usr/bin/env python3
"""AXIOM LINK v3：wire_axiom_link_v2.py の後に当てる（ビルドのたびに：wire_axiom_link.py → _v2 → _v3。既に入っていれば何もしない）。
2026-12-11、オーナー「画面切り替わんなくてもプレビューできるといい、音の形が」。

sound archeology の画面のまま、AXIOM VISION の映像を右下の小窓（iframe、AXIOM VISION の ?mode=preview）で見られるようにする。
- 画面の右下に「◎ 映像プレビュー」。押すと小窓が開く（もう一度押すか × で閉じる）。「大きく／小さく」「大きい窓で開く」。
- 小窓は AXIOM LINK でこのページにつながる（sender.embed。接続先のオリジンは AXIOM VISION に固定）。
鳴っている音・権限には触れない。
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'index.html')
s = open(P, encoding='utf-8').read()
if 'axpOpen' in s:
    print('already wired v3'); raise SystemExit(0)
if 'axlT(' not in s:
    raise SystemExit('run _build/wire_axiom_link_v2.py first')
PANEL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'axiom_preview_panel.js'), encoding='utf-8').read()
GLUE = r"""// 3. プレビュー小窓（v3）
const AXP_T={ja:['◎ 映像プレビュー','大きく','小さく','大きい窓で開く','閉じる'],en:['◎ Visual preview','Larger','Smaller','Open full window','Close'],
 de:['◎ Visual-Vorschau','Größer','Kleiner','Im großen Fenster öffnen','Schließen'],es:['◎ Vista previa visual','Más grande','Más pequeño','Abrir en ventana completa','Cerrar'],
 fr:['◎ Aperçu visuel','Plus grand','Plus petit','Ouvrir en grand','Fermer'],ko:['◎ 영상 미리보기','크게','작게','큰 창으로 열기','닫기'],
 pt:['◎ Prévia visual','Maior','Menor','Abrir em janela inteira','Fechar'],zh:['◎ 影像预览','放大','缩小','在大窗口中打开','关闭']};
const TX=i=>{const l=(document.documentElement.lang||'ja').toLowerCase().slice(0,2);return (AXP_T[l]||AXP_T.en)[i]};
const AXP_BOTTOM='100px',URL0=CFG.url,ENSURE=()=>(job=job||ensure()),OPEN_FULL=()=>{const w=window.open(CFG.url,'axiom-vision');if(!w)return;ENSURE().then(s=>s.windows.add(w)).catch(()=>{job=null})};
""" + PANEL + r"""
(()=>{const b=document.createElement('button');b.id='axlPreviewBtn';b.type='button';b.setAttribute('aria-pressed','false');b.textContent=TX(0);
 b.style.cssText='position:fixed;right:14px;bottom:104px;z-index:9997;padding:9px 14px;border-radius:999px;border:1px solid #e6c27a;background:#1c1a17;color:#f2ede4;font:13px system-ui,sans-serif;box-shadow:0 6px 20px #0008;cursor:pointer';
 b.onclick=()=>{axpOpen();b.hidden=!!axpBox};document.body.appendChild(b);
 const o=axpClose;axpClose=function(){o();b.hidden=false};
 new MutationObserver(()=>{b.textContent=TX(0)}).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
})();
"""
OLD = "})(); /*</ssa-axiom-link>*/"
if s.count(OLD) != 1:
    raise SystemExit('patch v3 glue: expected 1 match')
s = s.replace(OLD, GLUE + OLD)
open(P, 'w', encoding='utf-8').write(s)
print('wired axiom link v3')
