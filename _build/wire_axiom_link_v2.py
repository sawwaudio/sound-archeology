#!/usr/bin/env python3
"""AXIOM LINK 接続の分かりやすさ（2026-12-11、オーナー「SAE と SSA ともにスムーズに接続できるように UI 高めて」）。

wire_axiom_link.py の後に当てる（ビルドのたびに：wire_axiom_link.py → wire_axiom_link_v2.py。既に入っていれば何もしない）。
1. AXIOM VISION から開かれた時の案内（#axlOpenerBar）をページの言語で出す（ja/en/de/es/fr/ko/pt/zh。他は英語）。
   これまでは英語の画面でも日本語だった。説明の 1 行（「AXIOM VISION から開かれました…」）を足す。
2. 案内を画面の上に出す（下だと再生バーに重なっていた）。
3. 案内を出した時点で axiom-link-sender.js を先読みする（押してからの読み込みの待ちを減らす。音は鳴らさない）。
鳴っている音・接続先のオリジン・権限には触れない。
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'index.html')
s = open(P, encoding='utf-8').read()
if 'axlT(' in s:
    print('already wired v2'); raise SystemExit(0)


def rep(src, old, new, label):
    n = src.count(old)
    if n != 1:
        raise SystemExit(f'patch v2 {label}: expected 1 match, got {n}')
    return src.replace(old, new)


T = r"""const AXL_T={
 ja:['AXIOM VISION（映像アプリ）から開かれました。押すと曲が鳴り、映像がこの音に反応します。','▶ 音を流して AXIOM VISION とつなぐ','あとで','AXIOM VISION につなぎました。映像の窓で音の形を操作できます。','▶ もう一度つなぐ','つないでいます…'],
 en:['Opened from AXIOM VISION (visual app). Press to play; the visuals will react to this sound.','▶ Play and connect to AXIOM VISION','Later','Connected to AXIOM VISION. Shape the visuals in its window.','▶ Try again','Connecting…'],
 de:['Von AXIOM VISION (Visual-App) geöffnet. Drücken zum Abspielen – die Visuals reagieren auf diesen Klang.','▶ Abspielen und mit AXIOM VISION verbinden','Später','Mit AXIOM VISION verbunden. Gestalte die Visuals in dessen Fenster.','▶ Erneut versuchen','Verbinde…'],
 es:['Abierto desde AXIOM VISION (app visual). Pulsa para reproducir; las imágenes reaccionarán a este sonido.','▶ Reproducir y conectar con AXIOM VISION','Más tarde','Conectado con AXIOM VISION. Da forma a las imágenes en su ventana.','▶ Reintentar','Conectando…'],
 fr:['Ouvert depuis AXIOM VISION (app visuelle). Appuyez pour jouer ; les visuels réagiront à ce son.','▶ Jouer et connecter à AXIOM VISION','Plus tard','Connecté à AXIOM VISION. Façonnez les visuels dans sa fenêtre.','▶ Réessayer','Connexion…'],
 ko:['AXIOM VISION(영상 앱)에서 열렸습니다. 누르면 곡이 재생되고 영상이 이 소리에 반응합니다.','▶ 재생하고 AXIOM VISION에 연결','나중에','AXIOM VISION에 연결했습니다. 영상 창에서 소리의 형태를 조작할 수 있습니다.','▶ 다시 연결','연결 중…'],
 pt:['Aberto a partir do AXIOM VISION (app visual). Toque para reproduzir; o visual reagirá a este som.','▶ Reproduzir e conectar ao AXIOM VISION','Depois','Conectado ao AXIOM VISION. Molde o visual na janela dele.','▶ Tentar de novo','Conectando…'],
 zh:['从 AXIOM VISION（影像应用）打开。点击播放，影像会随这段声音变化。','▶ 播放并连接 AXIOM VISION','稍后','已连接 AXIOM VISION。可在影像窗口中调整声音的形态。','▶ 重新连接','正在连接…']};
const axlT=i=>{const l=(document.documentElement.lang||'ja').toLowerCase().slice(0,2);return (AXL_T[l]||AXL_T.en)[i]};
"""

s = rep(s, "// 2. AXIOM VISION から開かれた時\nif(/(^|[#&])axl=vision(&|$)/.test(location.hash.slice(1))&&window.opener){\n",
        "// 2. AXIOM VISION から開かれた時\n" + T + "if(/(^|[#&])axl=vision(&|$)/.test(location.hash.slice(1))&&window.opener){\n"
        " if(!window.AxiomLink){const pl=document.createElement('link');pl.rel='preload';pl.as='script';pl.href='axiom-link-sender.js';document.head.appendChild(pl)}\n", 'head')
s = rep(s, "box.style.cssText='position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:9999;display:flex;gap:10px;align-items:center;flex-wrap:wrap;justify-content:center;padding:14px 16px;background:#1c1a17;color:#f2ede4;border:1px solid #e6c27a;border-radius:14px;box-shadow:0 10px 40px #000a;max-width:calc(100vw - 24px)';",
        "box.style.cssText='position:fixed;left:50%;top:76px;transform:translateX(-50%);z-index:9999;display:flex;gap:10px;align-items:center;flex-wrap:wrap;justify-content:center;padding:14px 16px;background:#1c1a17;color:#f2ede4;border:1px solid #e6c27a;border-radius:14px;box-shadow:0 10px 40px #000a;max-width:min(560px,calc(100vw - 24px))';\n"
        " const tip=document.createElement('p');tip.style.cssText='flex-basis:100%;margin:0 0 2px;font-size:13px;line-height:1.5;text-align:center;color:#d9d2c5';tip.textContent=axlT(0);", 'style')
s = rep(s, "go.textContent='▶ 音を流して AXIOM VISION とつなぐ';", "go.textContent=axlT(1);", 'go')
s = rep(s, "no.textContent='あとで';\n box.append(go,no);", "no.textContent=axlT(2);\n box.append(tip,go,no);", 'no')
s = rep(s, "go.onclick=()=>{startPlay();go.disabled=true;(job=job||ensure()).then(s=>{if(!s.acceptOpener||!s.acceptOpener())throw Error('opener');box.remove();say('AXIOM VISION につなぎました。映像の窓で音の形を操作できます。')}).catch(e=>{job=null;go.disabled=false;go.textContent='▶ もう一度つなぐ（'+e.message+'）'})};",
        "go.onclick=()=>{startPlay();go.disabled=true;go.textContent=axlT(5);(job=job||ensure()).then(s=>{if(!s.acceptOpener||!s.acceptOpener())throw Error('opener');box.remove();say(axlT(3))}).catch(e=>{job=null;go.disabled=false;go.textContent=axlT(4)+'（'+e.message+'）'})};", 'click')
open(P, 'w', encoding='utf-8').write(s)
print('wired axiom link v2')
