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
BAR={'':('saw のサイト','自然を楽器にする','名曲を、実録の楽器で'),'en':('saw sites','Nature as an instrument','Masterpieces on real instruments'),
 'es':('Sitios de saw','La naturaleza como instrumento','Obras maestras con instrumentos reales'),'pt':('Sites da saw','A natureza como instrumento','Obras-primas com instrumentos reais'),
 'de':('saw-Seiten','Natur als Instrument','Meisterwerke mit echten Instrumenten'),'fr':('Sites saw','La nature comme instrument','Chefs-d’œuvre sur de vrais instruments'),
 'ko':('saw 사이트','자연을 악기로','명곡을 실제 악기로'),'zh':('saw 网站','把自然变成乐器','用真实乐器演奏名曲')}
# 2026-12-12 オーナー「saw から SAE とかに飛ぶと saw に戻れない」：バーの先頭に親ブランド saw を足す（saw は常に小文字）
SAW={'':'植物は使える','en':'Plants are useful','es':'Las plantas sirven','pt':'As plantas são úteis','de':'Pflanzen sind nützlich','fr':'Les plantes sont utiles','ko':'식물은 쓸모 있다','zh':'植物是有用的'}
CSS='<style id="sawwbar-css">nav.sawwbar{display:block!important;margin:0}.sawwbar{border-bottom:1px solid var(--line);background:rgba(19,16,52,.6)}.sawwbar .wrap{display:flex;gap:6px;align-items:center;padding:8px 0;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}.sawwbar .wrap::-webkit-scrollbar{display:none}.sawwbar .k{flex:none;font:600 11px/1 var(--disp);letter-spacing:.18em;color:var(--ink3);margin-right:6px}.sawwbar a{flex:none;display:flex;flex-direction:column;justify-content:center;min-height:44px;padding:5px 14px;border-radius:12px;border:1px solid var(--line);color:var(--ink2);text-decoration:none;line-height:1.25}.sawwbar a b{font:700 13px/1.2 var(--disp);color:var(--ink)}.sawwbar a span{font-size:11px;color:var(--ink3)}.sawwbar a[aria-current]{border-color:var(--mel);background:rgba(255,79,134,.12)}@media (max-width:700px){.sawwbar .k{display:none}.sawwbar .wrap{padding:8px 14px}}body{--sense-bg:#131034;--sense-rule:#332f59;--sense-accent:#ff659b;flex-direction:column}nav.senses,nav.sawwbar{width:100%}nav.senses>div{width:100%}@media(max-width:700px){nav.sawwbar .wrap{width:100%;gap:0;padding:0 5px}nav.sawwbar a{flex:1 1 0;align-items:center;min-height:46px;border:none;border-radius:0;padding:0 2px}nav.sawwbar a[aria-current]{background:none;box-shadow:inset 0 -2px var(--sense-accent)}nav.sawwbar a b{font-size:clamp(11px,3.2vw,13px)}nav.sawwbar a span{display:none}}</style>'
SENSE_LABELS = {
    '': ('嗅覚', '聴覚', '視覚', '味覚', '触覚', '第六感'),
    'en': ('Scent', 'Sound', 'Sight', 'Taste', 'Touch', 'Sixth sense'),
    'de': ('Geruch', 'Gehör', 'Sehen', 'Geschmack', 'Tasten', 'Sechster Sinn'),
    'es': ('Olfato', 'Oído', 'Vista', 'Gusto', 'Tacto', 'Sexto sentido'),
    'fr': ('Odorat', 'Ouïe', 'Vue', 'Goût', 'Toucher', 'Sixième sens'),
    'pt': ('Olfato', 'Audição', 'Visão', 'Paladar', 'Tato', 'Sexto sentido'),
    'ko': ('후각', '청각', '시각', '미각', '촉각', '육감'),
    'zh': ('嗅觉', '听觉', '视觉', '味觉', '触觉', '第六感'),
}
for d,(k,sae,ssa) in BAR.items():
    p=os.path.join(ROOT,d,'home.html');h=open(p,encoding='utf-8').read()
    a,b=T[d];hub='https://sawwaudio.github.io/'+('' if d=='' else 'en/')
    items=[('SAE',sae,hub+'?'+UTM,False),('SSA',ssa,'#top',True),('DAWW',a,hub+'daww/?'+UTM,False),('DJ','DJ Mix','/saww/#mixes',False)]
    bar='<nav class="sawwbar" aria-label="%s"><div class="wrap"><span class="k">%s</span>%s</div></nav>'%(k,k,''.join('<a href="%s"%s><b>%s</b><span>%s</span></a>'%(u,' aria-current="page"' if cur else '',n,t) for n,t,u,cur in items))
    h=re.sub(r'<nav class="sawwbar".*?</nav>','',h,flags=re.S);h=re.sub(r'<style id="sawwbar-css">.*?</style>','',h,flags=re.S)
    for filename in ("home.html", "links.html"):
        page = os.path.join(ROOT, d, filename)
        content = h if filename == "home.html" else open(page, encoding="utf-8").read()
        content = re.sub(r'<nav class="(?:senses|sawwbar)".*?</nav>', '', content, flags=re.S)
        content = re.sub(r'<style id="sawwbar-css">.*?</style>', '', content, flags=re.S)
        if filename == 'home.html':
            content = content.replace("height:690px;border:0", "height:950px;border:0")
            content = content.replace('allowfullscreen scrolling="no"', 'allowfullscreen')
            if '/assets/instagram-size.js' not in content:
                content = content.replace('</head>', '<script src="/assets/instagram-size.js"></script></head>')
        if filename == 'links.html':
            # Reuse the locale-specific home picker and keep visitors on links.html.
            picker = re.search(r'<details class="langsw language-picker".*?</details>', h, re.S).group()
            picker = picker.replace("home.html", "links.html").replace("<ul>", '<ul class="language-options">')
            content = re.sub(r'<details class="langsw language-picker".*?</details>', '', content, flags=re.S)
            content = content.replace('<main>', '<main>' + picker, 1)
            if '/assets/language-menu.css' not in content:
                content = content.replace('</head>', '<link rel="stylesheet" href="/assets/language-menu.css?v=2">'
                    '<style>main{padding-top:14px}.language-picker{align-self:flex-end;--line2:#554f88;--bg2:var(--card)}'
                    '.language-options{list-style:none;margin:0;text-align:left}</style></head>')
        if '/assets/senses.css' not in content:
            content = content.replace('</head>', '<link rel="stylesheet" href="/assets/senses.css"></head>')
        content = content.replace('</head>', CSS + '</head>')
        labels = SENSE_LABELS[d]
        sites = (('saw','saw'), ('saww','saww'), ('sawww','sawww'), ('伊寿','saw/food'), ('颯','sou'), ('遊','yu'))
        links = []
        for (name, path), label in zip(sites, labels):
            current = ' aria-current="true"' if path == 'saww' else ''
            links.append(f'<a href="/{path}/"{current}><b>{name}</b><span>{label}</span></a>')
        senses = f'<nav class="senses" aria-label="{k}"><div>{"".join(links)}</div></nav>'
        apps = bar if filename == 'home.html' else bar.replace('href="#top"', 'href="home.html"')
        content = content.replace('<body>', '<body>' + senses + apps, 1)
        content = content.replace('</body>', senses + '</body>', 1)
        with open(page, 'w', encoding='utf-8') as output:
            output.write(content)
print('saww bar', len(BAR))
