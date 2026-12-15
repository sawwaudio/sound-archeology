#!/usr/bin/env python3
"""AXIOM LINK v3：wire_axiom_link_v2.py の後に当てる（ビルドのたびに：wire_axiom_link.py → _v2 → _v3。既に入っていれば何もしない）。
2026-12-11、オーナー「画面切り替わんなくてもプレビューできるといい、音の形が」。

sound archeology の画面のまま、AXIOM VISION の映像を右下の小窓（iframe、AXIOM VISION の ?mode=preview）で見られるようにする。
- 画面の右下（スマホではヘッダー）に映像プレビューのボタン。押すと小窓が開き、× で閉じる。「大きく／小さく」「大きい窓で開く」。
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
const AXP_BOTTOM='var(--preview-bottom,100px)',URL0=CFG.url,ENSURE=()=>(job=job||ensure()),OPEN_FULL=()=>{const w=window.open(CFG.url,'axiom-vision');if(!w)return;ENSURE().then(s=>s.windows.add(w)).catch(()=>{job=null})};
""" + PANEL + r"""
(()=>{
 const b=document.createElement('button');
 b.id='axlPreviewBtn';b.type='button';b.setAttribute('aria-pressed','false');
 b.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="1.5" y="4" width="21" height="16" rx="4"/><path d="M4 12h3l2-4 4 8 3-6 1 2h3" stroke-linejoin="round"/></svg><span></span>';
 const label=()=>{b.title=TX(0).replace(/^◎ /,'');b.setAttribute('aria-label',b.title);b.lastChild.textContent=b.title};
 label();
 new MutationObserver(label).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
 const mobile=matchMedia('(max-width:1060px)');
 const place=()=>{if(mobile.matches)document.querySelector('.headTools').prepend(b);else document.body.append(b)};
 place();mobile.addEventListener('change',place);
 b.onclick=()=>{axpOpen();b.hidden=!!axpBox};
 const close=axpClose;axpClose=function(){close();b.hidden=false;b.focus({preventScroll:true})};
})();
"""
OLD = "})(); /*</ssa-axiom-link>*/"
if s.count(OLD) != 1:
    raise SystemExit('patch v3 glue: expected 1 match')
STYLE = r"""<style id="ssa-preview-layout">
/* 小窓と起動ボタンが再生・停止に重ならないようにする */
:root { --preview-bottom:calc(var(--dock-h) + 24px + env(safe-area-inset-bottom)); }
#axlPreviewBtn { position:fixed; right:14px; bottom:var(--preview-bottom); z-index:32; display:flex; align-items:center; justify-content:center; gap:8px; background:var(--screen-2); color:var(--chords); border-color:var(--line); }
#axlPreviewBtn svg { width:20px; height:20px; }
#axlPreview { max-height:calc(100dvh - var(--preview-bottom) - env(safe-area-inset-top) - 10px); }
#axlPreview > div button { min-height:44px !important; min-width:44px; }
#axlPreview iframe { min-height:0; }
@media(max-width:1060px) {
  :root { --preview-bottom:calc(var(--dock-h) + 84px + env(safe-area-inset-bottom)); }
  #axlPreviewBtn { position:static; flex:none; min-width:44px; padding:0 12px; font-size:.85rem; }
}
@media(max-width:860px) {
  #axlPreviewBtn { width:44px; padding:0; }
  #axlPreviewBtn span { display:none; }
}
@media(max-width:445px) {
  .appbar { gap:6px; padding-inline:12px; }
  .appbar .headTools { flex:none; gap:5px; }
  .appbar #langSelect { width:100px; font-size:.82rem; padding:0 20px 0 10px; background-position:right 6px center; }
  .appbar .logo { font-size:clamp(.84rem,4vw,1rem); gap:5px; }
  .appbar .logo svg { flex:none; width:27px; }
}
@media(max-width:360px) {
  .appbar .logo { font-size:.8rem; }
  .appbar .logo svg { width:23px; }
  .appbar #langSelect { width:90px; }
}
</style>
"""
if 'id="ssa-preview-layout"' not in s:
    s = s.replace('</head>', STYLE + '</head>', 1)
s = s.replace(OLD, GLUE + OLD)
open(P, 'w', encoding='utf-8').write(s)
print('wired axiom link v3')
