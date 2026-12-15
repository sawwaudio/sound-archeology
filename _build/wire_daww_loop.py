#!/usr/bin/env python3
"""Apply the shared DAWW loop controls after importing SSA's DAWW and normalizing its name.

Run with python3 -B _build/wire_daww_loop.py. SSA has the arrangement editor but
no Session, automation, warp or note lanes. Keep its audio sources, recorder,
storage format, export gate and credits intact.
"""
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "index.html"
html = path.read_text(encoding="utf-8")
start = html.index("/* v0.99 DAWW（オーナー")
end = html.index("</script>", start)
editor = html[start:end]

if "function loopSelection()" in editor:
    if 'id="ssa-daww-loop"' not in html or "id:'dawLoopSelection'" not in editor:
        raise ValueError("Incomplete DAWW patch")
    raise SystemExit(0)


def replace(old, new, count=1):
    global editor
    if editor.count(old) != count:
        raise ValueError(f"Check imported DAWW source near {old!r}")
    editor = editor.replace(old, new)


def section(before, until, new):
    a = editor.index(before)
    b = editor.index(until, a + len(before))
    replace(editor[a:b], new)


# Same eight languages as the score browser. Only the time and sample name
# bypass the dictionary, so changing language preserves the current selection.
labels = """(()=>{
 const labels={
  "複数選択":["Multi-select","Selección múltiple","Seleção múltipla","Mehrfachauswahl","Sélection multiple","다중 선택","多选"],
  "クリップを押して選択・解除":["Tap clips to add or remove them from the selection","Toca los clips para seleccionarlos o deseleccionarlos","Toque nos clipes para selecionar ou desmarcar","Clips durch Antippen aus- oder abwählen","Touchez les clips pour les sélectionner ou les désélectionner","클립을 탭하여 선택하거나 해제하세요","轻点片段以选中或取消选择"],
  "選択区間を全トラックで繰り返し再生（Shift + L）":["Loop the selected range across all tracks (Shift + L)","Repetir el intervalo en todas las pistas (Shift + L)","Repetir o trecho em todas as faixas (Shift + L)","Auswahl auf allen Spuren wiederholen (Shift + L)","Lire la sélection en boucle sur toutes les pistes (Shift + L)","모든 트랙에서 선택한 구간 반복 (Shift + L)","在所有音轨上循环播放选区 (Shift + L)"],
  "⟲ ループ解除":["⟲ Loop off","⟲ Quitar bucle","⟲ Desligar loop","⟲ Loop aus","⟲ Fin de boucle","⟲ 반복 해제","⟲ 关闭循环"],
  "⟲ 選択をループ":["⟲ Loop selection","⟲ Repetir selección","⟲ Repetir seleção","⟲ Auswahl loopen","⟲ Boucler la sélection","⟲ 선택 구간 반복","⟲ 循环选区"],
  "⟲ 素材を反復":["⟲ Repeat sample","⟲ Repetir muestra","⟲ Repetir amostra","⟲ Sample wiederholen","⟲ Répéter le son","⟲ 샘플 반복","⟲ 重复采样"],
  "ループ中の書き出しはこの範囲のみ":["Only the loop range is exported","Solo se exporta el bucle","Só o trecho em loop é exportado","Nur der Loop wird exportiert","Seule la boucle est exportée","반복 구간만 내보냅니다","仅导出循环区间"]
 };
 const d=window.SA_I18N;
 for(const [ja,values] of Object.entries(labels)){
  d.EXACT[ja]=values[0];
  ["es","pt","de","fr","ko","zh"].forEach((l,i)=>{d.X[l][values[0]]=values[i+1]})
 }
})();
"""
replace("(()=>{'use strict';", labels + "(()=>{'use strict';")
replace("L ループ、M", "L ループ、Shift+L 選択区間をループ、M")
section("function undo(){", "// ───────── 音の仕組み", """function restoreEdit(snapshot){
 const b=posB();P=JSON.parse(snapshot);
 P.playhead=P.loop.on&&b>=P.loop.b?P.loop.a:b;
 after(P.playhead)
}
function undo(){if(!hist.length)return;fut.push(snap());restoreEdit(hist.pop())}
function redo(){if(!fut.length)return;hist.push(snap());restoreEdit(fut.pop())}
function after(fromB){sel=new Set([...sel].filter(id=>P.clips.some(c=>c.id===id)));dirty=true;clearTimeout(saveT);saveT=setTimeout(save,700);updateUndo();renderAll();if(playingNow())resched(fromB)}
""")
replace("const clipEndB=c=>c.start+s2b(c.len);", """const clipEndB=c=>c.start+s2b(c.len);
// Loop the arrangement interval, independent of each clip's own sample-repeat flag.
let multiPick=false;
function selectedRange(cs){
 let a=Infinity,b=0;for(const c of cs){a=Math.min(a,c.start);b=Math.max(b,clipEndB(c))}
 return {a,b}
}
function sameRange({a,b}){return P.loop.on&&Math.abs(P.loop.a-a)<1e-7&&Math.abs(P.loop.b-b)<1e-7}
function loopStamp(b){
 const n=Math.round(b2s(b)*100);
 return Math.floor(n/6000)+':'+String(Math.floor(n/100)%60).padStart(2,'0')+'.'+String(n%100).padStart(2,'0')
}
function loopLabel({a,b}){return loopStamp(a)+' – '+loopStamp(b)}
function changeLoop(range,play=false){
 // Read the running position BEFORE changing the mapping. Disabling a loop after
 // several passes must continue from the audible position, not the elapsed time.
 const b=posB(),position=play||(range.on&&b>=range.b)?range.a:b;
 touch();P.loop=range;P.playhead=position;after(position);
 if(play){if(!run)start();scrollToPlayhead(false)}
}
function toggleLoop(){changeLoop({...P.loop,on:!P.loop.on})}
function loopSelection(){
 if(rec||!sel.size)return;
 const range=selectedRange(P.clips.filter(c=>sel.has(c.id)));
 if(!Number.isFinite(range.a)||!Number.isFinite(range.b)||range.b<=range.a)return;
 const focused=document.activeElement===$('dawLoopSelection');
 multiPick=false;
 if(sameRange(range))toggleLoop();
 else changeLoop({...range,on:true},true);
 if(focused)$('dawLoopSelection')?.focus({preventScroll:true})
}
function seekBeat(b){P.playhead=Math.max(0,b);if(run)resched(P.playhead);draw()}""")
section("function resched(){", "const posB=", """function resched(b=posB()){if(!run)return;const t=ctx.currentTime;for(const v of run.live){try{v.g.gain.cancelScheduledValues(t);v.g.gain.setTargetAtTime(0,t,.01);v.src.stop(t+.06)}catch(e){}}run.live=[];run.done.clear();run.t0=t+.05;run.b0=b;run.until=run.t0;run.iter=0;mixUpdate()}
function mapB(t){if(!run)return P.playhead;let b=run.b0+s2b(t-run.t0);const L0=P.loop;
 // Rounding at fractional clip ends can otherwise leave tick() on the same boundary.
 if(L0.on&&L0.b>L0.a&&run.b0<L0.b&&b>=L0.b-1e-8){
  const span=L0.b-L0.a,rem=(b-L0.b)%span;b=L0.a+(rem<1e-8||span-rem<1e-8?0:rem)
 }
 return b}
""")
replace("if(segEnd!==Infinity&&reach<=hor+1e-9)run.iter++;",
        "if(segEnd!==Infinity&&reach<=hor+1e-9){run.iter++;run.done.clear()}")
replace("onclick:()=>{touch();P.loop.on=!P.loop.on;after()}", "onclick:toggleLoop")
replace("const was=!!run;stop();P.playhead=P.loop.on?P.loop.a:0;scrollToPlayhead(true);if(was)start();draw()",
        "seekBeat(P.loop.on?P.loop.a:0);scrollToPlayhead(true)")
section(" const status=E('p',{class:'dawStatus", " root.append(top,", """ const status=E('div',{class:'dawStatus micro'},
  E('span',{id:'dawStatus',role:'status','aria-live':'polite'}),
  E('output',{id:'dawLoopRange',hidden:true}));
""")
replace("if(!cs.length){box.append", "if(!cs.length){multiPick=false;box.append")
section(" box.append(E('div',{class:'dawInsHead'", "  E('div',{class:'dawInsGrid'", """ const range=selectedRange(cs),active=sameRange(range);
 const name=srcName(c.src)+(cs.length>1?' +'+(cs.length-1):'');
 box.append(E('div',{class:'dawInsHead dawSelection'},
   E('div',{class:'dawSelectionInfo','data-i18n-skip':true},E('strong',{text:name,title:name}),E('span',{text:loopLabel(range)+' · '+b2s(range.b-range.a).toFixed(2)+' s'})),
   P.clips.length>1?E('button',{type:'button',class:'dawBtn dawWide',id:'dawMultiPick','aria-pressed':String(multiPick),
    text:LL('複数選択','Multi-select'),onclick:e=>{multiPick=!multiPick;e.currentTarget.setAttribute('aria-pressed',String(multiPick));if(multiPick)setStatus(LL('クリップを押して選択・解除','Tap clips to add or remove them from the selection'))}}):null,
   E('button',{type:'button',class:'dawBtn dawWide',id:'dawLoopSelection','aria-pressed':String(active),disabled:!!rec,
    'aria-keyshortcuts':'Shift+L',title:LL('選択区間を全トラックで繰り返し再生（Shift + L）','Loop the selected range across all tracks (Shift + L)'),
    text:active?LL('⟲ ループ解除','⟲ Loop off'):LL('⟲ 選択をループ','⟲ Loop selection'),onclick:loopSelection})),
""")
replace("text:'⟲ ループ',onclick:()=>{touch();for(const x of cs)x.loop=!c.loop;",
        "text:'⟲ 素材を反復',onclick:()=>{const on=!c.loop;touch();for(const x of cs)x.loop=on;")
replace("touch();for(const x of cs)x.rev=!c.rev;", "const on=!c.rev;touch();for(const x of cs)x.rev=on;")
replace(" $('dawLoop').setAttribute", """ const range=$('dawLoopRange');range.hidden=!P.loop.on;range.textContent=P.loop.on?'⟲ '+loopLabel(P.loop):'';
 range.title=LL('ループ中の書き出しはこの範囲のみ','Only the loop range is exported');
 if($('dawLoopSelection'))$('dawLoopSelection').disabled=!!rec;
 $('dawLoop').setAttribute""")

# Preview a ruler drag without changing playback or consuming an undo step.
replace(" // ループ範囲\n", " // ループ範囲\n const region=drag?.range||P.loop;\n")
replace("if(P.loop.b>P.loop.a){const x0=xOfB(P.loop.a),x1=xOfB(P.loop.b);c.fillStyle=P.loop.on?",
        "if(region.b>region.a){const x0=xOfB(region.a),x1=xOfB(region.b);c.fillStyle=region.on?", 2)
section("  if(h.zone==='ruler'){if(y<12", " cv.addEventListener('pointermove'", """  if(h.zone==='ruler'){if(y<12||e.shiftKey){drag={k:'loop',x0:x,b0:Math.max(0,snapB(bOfX(x)))};}else{seekBeat(snapB(bOfX(x)));drag={k:'seek'}}draw();return}
  if(h.zone==='clip'){const c=h.c;if(multiPick){sel.has(c.id)?sel.delete(c.id):sel.add(c.id);renderInspector();draw();return}
   if(e.shiftKey){sel.has(c.id)?sel.delete(c.id):sel.add(c.id)}else if(!sel.has(c.id))sel=new Set([c.id]);renderInspector();
   const copied=e.altKey&&h.part==='body';if(copied){touch();const copies=P.clips.filter(x=>sel.has(x.id)).map(x=>({...x,src:{...x.src},id:newId()}));P.clips.push(...copies);sel=new Set(copies.map(x=>x.id));}
   drag={k:h.part,x0:x,y0:y,orig:P.clips.filter(x=>sel.has(x.id)).map(x=>({id:x.id,start:x.start,len:x.len,off:x.off,fi:x.fi,fo:x.fo,tr:x.tr})),ti0:h.ti,moved:copied};draw();return}
  sel.clear();renderInspector();if(h.zone==='lane')seekBeat(snapB(bOfX(x)));drag={k:'pan',x0:e.clientX,y0:e.clientY,sx:scrollX,sy:scrollY};draw()});
""")
section("  if(drag.k==='seek')", "  if(drag.k==='pan')", """  if(drag.k==='seek'){seekBeat(snapB(bOfX(x)));return}
  if(drag.k==='loop'){const b=Math.max(0,snapB(bOfX(x)));
   drag.range=Math.abs(drag.b0-b)>=.25?{on:true,a:Math.min(drag.b0,b),b:Math.max(drag.b0,b)}:null;draw();return}
""")
replace("  const db=s2b((x-drag.x0)/pps());drag.moved=true;", """  if(!drag.moved){if(Math.hypot(x-drag.x0,y-drag.y0)<(e.pointerType==='mouse'?1:4))return;touch();drag.moved=true}
  const db=s2b((x-drag.x0)/pps());""")
replace("if(!d.moved&&hist.length)hist.pop();else{after()}}else if(d.k==='loop'){touch();after()}",
        "if(d.moved)after()}else if(d.k==='loop'&&d.range&&e.type==='pointerup'){changeLoop(d.range);return}")
replace("if(h.zone==='clip'){P.playhead=", "if(h.zone==='clip'&&!multiPick){P.playhead=")
replace("else if(k==='l'||k==='L'){touch();P.loop.on=!P.loop.on;after()}",
        "else if(!mod&&(k==='l'||k==='L')){if(e.repeat)return;e.shiftKey?loopSelection():toggleLoop()}")
replace("if(k==='Home'){P.playhead=0;scrollX=0;draw()}",
        "if(k==='Home'){e.preventDefault();seekBeat(P.loop.on?P.loop.a:0);scrollToPlayhead(true)}")

style = """<style id="ssa-daww-loop">
/* Arrangement loop controls */
.daw .dawSelection{align-items:center;gap:8px}
.daw .dawSelectionInfo{flex:1;min-width:0}
.daw .dawSelectionInfo>*{display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.daw .dawSelectionInfo span,.daw #dawLoopRange{font:11.5px/1.5 ui-monospace,Menlo,monospace;font-variant-numeric:tabular-nums}
.daw .dawSelectionInfo span{color:#b4bfb8}
.daw .dawSelection .dawBtn{min-height:44px;white-space:nowrap}
.daw #dawLoopSelection[aria-pressed=true]{color:#141a17;background:#e6c27a}
.daw .dawStatus{display:flex;align-items:center;gap:8px}
.daw #dawLoopRange{color:#e6c27a;white-space:nowrap;margin-left:auto}
@media(max-width:820px){
 .daw .dawSelection{gap:5px}
 .daw .dawSelection .dawBtn{padding:0 9px;font-size:12px}
 .daw .dawSelectionInfo span{font-size:10px}
}
.daw #dawStatus{min-width:0;overflow-wrap:anywhere}
@media(max-width:420px){
 .daw .dawSelection{flex-wrap:wrap}
 .daw .dawSelectionInfo{flex-basis:100%;display:flex;gap:8px;justify-content:space-between;align-items:baseline}
 .daw .dawSelectionInfo span{flex-shrink:0}
 .daw .dawSelection .dawBtn{flex:1}
}
</style>
"""
out = html[:start] + editor + html[end:]
if 'id="ssa-daww-loop"' not in out:
    out = out.replace("</head>", style + "</head>", 1)
path.write_text(out, encoding="utf-8")
