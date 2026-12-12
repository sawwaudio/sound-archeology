# 2026-12-12 オーナー「DAWW とアキソンビジョンについて…共通するサイトに飛ばしたり…それぞれのページがあってもいい」
# home.html（8 言語）のフッター「姉妹アプリ」の欄に、公式サイトの DAWW・AXIOM VISION のページへの案内を足す。
# SSA を作り直した後にもう一度流す（何度流しても同じ結果）。
import os,re
ROOT=os.path.join(os.path.dirname(__file__),'..')
T={'':('作った音を並べて曲にする','音を形にする'),'en':('Arrange your sounds into a track','Giving sound a form'),
 'es':('Ordena tus sonidos en una pista','Dar forma al sonido'),'pt':('Organize seus sons em uma faixa','Dar forma ao som'),
 'de':('Ordne deine Klänge zu einem Track','Dem Klang eine Form geben'),'fr':('Arrangez vos sons en un morceau','Donner une forme au son'),
 'ko':('만든 소리를 배치해 곡으로','소리를 형태로'),'zh':('把声音排列成曲子','让声音成形')}
UTM='utm_source=sound_archeology&utm_medium=referral&utm_campaign=products'
n=0
for d,(a,b) in T.items():
    p=os.path.join(ROOT,d,'home.html');h=open(p,encoding='utf-8').read()
    h=re.sub(r'<a class="fProd".*?</span>','',h,flags=re.S)
    base='https://sawwaudio.github.io/'+('' if d=='' else 'en/')
    add=(f'<a class="fProd" href="{base}daww/?{UTM}">DAWW</a><span class="fProd">{a}</span>'
         f'<a class="fProd" href="{base}axiom-vision/?{UTM}">AXIOM VISION</a><span class="fProd">{b}</span>')
    m=re.search(r'(<a href="https://sawwaudio\.github\.io/(?:en/)?\?utm_source=sound_archeology[^"]*">saww audio ecosystem</a><span>[^<]*</span>)',h)
    assert m,p
    h=h[:m.end()]+add+h[m.end():];open(p,'w',encoding='utf-8').write(h);n+=1
print('products links',n)

# 2026-12-12 オーナー「全てのサイト類を見直して綺麗に回遊出来るように」：見出しのすぐ下に saww のアプリ 4 つのバー（公式サイトの「アプリ」バーと同じ並び）
BAR={'':('saww のアプリ','自然を楽器にする','名曲を、実録の楽器で'),'en':('saww apps','Nature as an instrument','Masterpieces on real instruments'),
 'es':('Apps de saww','La naturaleza como instrumento','Obras maestras con instrumentos reales'),'pt':('Apps da saww','A natureza como instrumento','Obras-primas com instrumentos reais'),
 'de':('saww-Apps','Natur als Instrument','Meisterwerke mit echten Instrumenten'),'fr':('Apps saww','La nature comme instrument','Chefs-d’œuvre sur de vrais instruments'),
 'ko':('saww 앱','자연을 악기로','명곡을 실제 악기로'),'zh':('saww 应用','把自然变成乐器','用真实乐器演奏名曲')}
CSS='<style id="sawwbar-css">nav.sawwbar{display:block!important;margin:0}.sawwbar{border-bottom:1px solid var(--line);background:rgba(19,16,52,.6)}.sawwbar .wrap{display:flex;gap:6px;align-items:center;padding:8px 0;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}.sawwbar .wrap::-webkit-scrollbar{display:none}.sawwbar .k{flex:none;font:600 11px/1 var(--disp);letter-spacing:.18em;color:var(--ink3);margin-right:6px;text-transform:uppercase}.sawwbar a{flex:none;display:flex;flex-direction:column;justify-content:center;min-height:44px;padding:5px 14px;border-radius:12px;border:1px solid var(--line);color:var(--ink2);text-decoration:none;line-height:1.25}.sawwbar a b{font:700 13px/1.2 var(--disp);color:var(--ink)}.sawwbar a span{font-size:11px;color:var(--ink3)}.sawwbar a[aria-current]{border-color:var(--mel);background:rgba(255,79,134,.12)}@media (max-width:700px){.sawwbar .k{display:none}.sawwbar .wrap{padding:8px 14px}}</style>'
for d,(k,sae,ssa) in BAR.items():
    p=os.path.join(ROOT,d,'home.html');h=open(p,encoding='utf-8').read()
    a,b=T[d];hub='https://sawwaudio.github.io/'+('' if d=='' else 'en/')
    items=[('SAE',sae,hub+'?'+UTM,False),('SSA',ssa,'#top',True),('DAWW',a,hub+'daww/?'+UTM,False),('AXIOM VISION',b,hub+'axiom-vision/?'+UTM,False)]
    bar='<nav class="sawwbar" aria-label="%s"><div class="wrap"><span class="k">%s</span>%s</div></nav>'%(k,k,''.join('<a href="%s"%s><b>%s</b><span>%s</span></a>'%(u,' aria-current="page"' if cur else '',n,t) for n,t,u,cur in items))
    h=re.sub(r'<nav class="sawwbar".*?</nav>','',h,flags=re.S);h=re.sub(r'<style id="sawwbar-css">.*?</style>','',h,flags=re.S)
    i=h.index('</header>')+len('</header>');h=h[:i]+'\n'+bar+h[i:].lstrip('\n') if False else h[:i]+bar+h[i:]
    h=h.replace('</head>',CSS+'</head>',1);open(p,'w',encoding='utf-8').write(h)
print('saww bar',len(BAR))
