#!/usr/bin/env python3
"""AXIOM LINK：sound archeology（ビルド済み index.html）に、AXIOM VISION で動画を作る接続を入れる。

本体のソースは非公開のため、ビルドのたびに最後にこれを当てる（何度当てても同じ結果。既に入っていれば何もしない）：
    python3 _build/wire_axiom_link.py
あわせて axiom-link-sender.js（AXIOM LINK 1.0.0-draft.3、SAE と同じもの）をリポジトリ直下に置く。

1. 「書き出す」の「曲を聴く動画」の下に「AXIOM VISION で映像を作る」の行を足す。押すと AXIOM VISION を
   9:16・リール用（?mode=reel）で開き、止まっていれば変形版を鳴らして接続する。AXIOM VISION 側で音の形を操作しながら
   音つきのリールを録画できる（sound archeology のリールは無料でも音つきのため、AXIOM VISION にも音の書き出しを許す。
   オーナー確認 2026-12-11）。
2. 逆向き：AXIOM VISION の「SSA」ボタンから開かれた時（#axl=vision があり window.opener がある）、
   「▶ 音を流して AXIOM VISION とつなぐ」を出す。押した時だけ鳴らして、開いた窓からの接続要求に応じる。
3. 分岐元は studio.monitor（全体音量・最終リミッターの後。ルーパーとDAWWの音も含む）。並列に分けるだけで、
   鳴っている音には触れない。接続先のオリジンは AXIOM VISION に固定（URL の値では変えられない）。
4. 曲の出典（版・浄書者・ライセンス）とピアノ音源のクレジットを source.add で送る。AXIOM VISION のリールの下に焼き込まれる。
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'index.html')
s = open(P, encoding='utf-8').read()


def rep(src, old, new, label):
    n = src.count(old)
    if n != 1:
        raise SystemExit(f'patch {label}: expected 1 match, got {n}')
    return src.replace(old, new)


if '<ssa-axiom-link>' in s:
    print('already wired'); sys.exit(0)

ROW = ('<li class="study-reel axiom-vision-reel"><div><b>AXIOM VISION で映像を作る</b>'
       '<span>映像アプリ AXIOM VISION を縦画面で開き、いま鳴っている音に反応する映像を、形や動きを操作しながら音つきの動画にします。</span></div>'
       '<button id="axiomVisionReel" type="button">◎ AXIOM VISION で映像を作る</button>\n'
       '            <small id="axiomVisionStatus" role="status"></small></li>\n')
s = rep(s, 'id="listenReelCaption" type="button">説明文をコピー</button></div></li>\n',
        'id="listenReelCaption" type="button">説明文をコピー</button></div></li>\n          ' + ROW, 'reel row')

GLUE = r'''<script>/*<ssa-axiom-link>*/ /* AXIOM LINK：AXIOM VISION へ音を送り、リール（音つき動画）を作る。鳴っている音には触れない（並列の分岐だけ）。 */
(()=>{
const DEV=/^(localhost|127\.0\.0\.1)$/.test(location.hostname);
const AXIOM_VISION={url:'https://sawwwvision.github.io/axiom-vision/',origins:['https://sawwwvision.github.io']};
// 開発時：AXIOM VISION のリポジトリを 127.0.0.1:8799 で配信
const CFG=DEV?{url:'http://127.0.0.1:8799/index.html',origins:['http://127.0.0.1:8799']}:AXIOM_VISION;
const $id=id=>document.getElementById(id);
let sender=null,job=null;
const say=t=>{const e=$id('axiomVisionStatus');if(e)e.textContent=t};
const load=src=>new Promise((ok,ng)=>{const e=document.createElement('script');e.src=src;e.onload=ok;e.onerror=()=>ng(Error('load '+src));document.head.appendChild(e)});
const isPlaying=()=>!!(playing || window.__looper?.active() || window.__daw?.active());
const startPlay=()=>{if(!isPlaying()){const b=$id('playCurrent')||$id('playOriginal');if(b)b.click()}};
function credits(){let sc=null;try{sc=original}catch(e){}if(!sc)return [];const it=sc.catalogue||{};
 let comp=sc.composer||'';try{if(typeof composerNames==='object'&&composerNames[it.composer||sc.composer])comp=composerNames[it.composer||sc.composer]}catch(e){}
 const out=[{id:1,jp:(comp?comp+'「'+(sc.title||'')+'」':(sc.title||'')),author:[it.provider||'Mutopia',it.edition,it.author].filter(Boolean).join(' · '),license:it.license||null,group:'score'},
  {id:2,jp:'Piano: Salamander Grand Piano',author:'Alexander Holm',license:'CC BY 3.0',group:'instrument'}];
 try{if(typeof orchKindsInUse==='function'&&orchKindsInUse().length)out.push({id:3,jp:'Instruments: VSCO-2-CE / VCSL',author:'Versilian Studios',license:'CC0',group:'instrument'})}catch(e){}
 return out}
function ensure(){
 if (!job) job = connectSender().catch(error => { job = null; throw error; });
 return job;
}
async function connectSender(){
 if(sender)return sender;
 // 音の出口ができるのを待つ（▶ と同時に audio() を二重に呼ぶと初期化の途中を踏むため、自分では 1 秒たっても誰も始めない時だけ呼ぶ）
 const ok=()=>{try{return !!(ctxAudio&&studio.monitor&&liveRack)}catch(e){return false}};
 for(let i=0;i<200&&!ok();i++){let ls=null;try{ls=liveStrip}catch(e){}if(i===20&&!ls&&typeof audio==='function')audio().catch(()=>{});await new Promise(r=>setTimeout(r,50))}
 if(!ok())throw Error('audio');
 if(ctxAudio.state!=='running')await ctxAudio.resume().catch(()=>{});
 if(!window.AxiomLink)await load('axiom-link-sender.js');
 sender=await AxiomLink.AxiomLinkSender.create({ctx:ctxAudio,app:'saww-sound-archeology',visionOrigins:CFG.origins,
  sources:[{id:0xFFFF,node:studio.monitor,label:'master',position:'post-master/limiter',includesReverb:true}],
  // リールの音：sound archeology のリールは無料でも音つきなので、AXIOM VISION のリールにも音を許す（オーナー確認 2026-12-11）
  getGrant:ids=>AxiomLink.makeGrant({pcm:true,audioExport:true,channels:ids}),
  getMetadata:()=>{let t=null,tr=null,g=null,ti=null;try{t=tempo;tr=transform;g=masterMix.gain;ti=original&&original.title}catch(e){}return {tempo:t,transform:tr,masterGain:g,title:ti,playing:isPlaying()}}});
 let lastPlaying=null,lastTempo=null,lastKey='',lastIds=[];
 setInterval(()=>{try{
  const p=isPlaying();if(p!==lastPlaying){lastPlaying=p;sender.emit(p?'transport.play':'transport.stop',{})}
  let t=null;try{t=tempo}catch(e){}if(t!==lastTempo&&t){lastTempo=t;sender.emit('transport.set',{bpm:t,bpmSource:'score'})}
  const cr=credits(),key=JSON.stringify(cr);if(key!==lastKey){lastKey=key;for(const id of lastIds)sender.emit('source.remove',{id});for(const c of cr)sender.emit('source.add',c);lastIds=cr.map(c=>c.id);sender.metadataChanged()}
 }catch(e){}},500);
 return sender}
window.sawwAxiomLink={ensure,config:CFG,get sender(){return sender}};
// 1. 書き出す → AXIOM VISION で映像を作る（ポップアップを止められないよう、クリックの中ですぐ開く）
const rb=$id('axiomVisionReel');
if(rb)rb.addEventListener('click',()=>{
 const w=window.open(CFG.url+(CFG.url.includes('?')?'&':'?')+'mode=reel','axiom-vision');
 if(!w){say('AXIOM VISION の窓を開けませんでした。このサイトのポップアップを許可してください。');return}
 startPlay();say('AXIOM VISION につないでいます…');
 job=job||ensure();job.then(s=>{s.windows.add(w);say('AXIOM VISION の窓で、形を選んで「録画」を押すと音つきの動画になります。')}).catch(e=>{job=null;say('AXIOM VISION とつなげませんでした（'+e.message+'）。')});
});
// 2. AXIOM VISION から開かれた時
if(/(^|[#&])axl=vision(&|$)/.test(location.hash.slice(1))&&window.opener){
 const box=document.createElement('div');box.id='axlOpenerBar';box.setAttribute('role','dialog');box.setAttribute('aria-label','AXIOM VISION');
 box.style.cssText='position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:9999;display:flex;gap:10px;align-items:center;flex-wrap:wrap;justify-content:center;padding:14px 16px;background:#1c1a17;color:#f2ede4;border:1px solid #e6c27a;border-radius:14px;box-shadow:0 10px 40px #000a;max-width:calc(100vw - 24px)';
 const go=document.createElement('button');go.type='button';go.className='primary';go.textContent='▶ 音を流して AXIOM VISION とつなぐ';
 const no=document.createElement('button');no.type='button';no.textContent='あとで';
 box.append(go,no);document.body.appendChild(box);
 no.onclick=()=>box.remove();
 go.onclick=()=>{startPlay();go.disabled=true;(job=job||ensure()).then(s=>{if(!s.acceptOpener||!s.acceptOpener())throw Error('opener');box.remove();say('AXIOM VISION につなぎました。映像の窓で音の形を操作できます。')}).catch(e=>{job=null;go.disabled=false;go.textContent='▶ もう一度つなぐ（'+e.message+'）'})};
}
})(); /*</ssa-axiom-link>*/</script>
'''
s = rep(s, '</script>\n</body>\n</html>\n', '</script>\n' + GLUE + '</body>\n</html>\n', 'glue')
open(P, 'w', encoding='utf-8').write(s)
print('wired axiom link')
