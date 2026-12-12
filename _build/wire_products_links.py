# 2026-12-12 オーナー「DAWW とアキソンビジョンについて…共通するサイトに飛ばしたり…それぞれのページがあってもいい」
# home.html（8 言語）のフッター「姉妹アプリ」の欄に、公式サイトの DAWW・AXIOM VISION のページへの案内を足す。
# SSA を作り直した後にもう一度流す（何度流しても同じ結果）。
import os,re
ROOT=os.path.join(os.path.dirname(__file__),'..')
T={'':('作った音を並べて曲にする','音で動く映像'),'en':('Arrange your sounds into a track','Visuals that move with sound'),
 'es':('Ordena tus sonidos en una pista','Visuales que se mueven con el sonido'),'pt':('Organize seus sons em uma faixa','Visuais que se movem com o som'),
 'de':('Ordne deine Klänge zu einem Track','Visuals, die sich mit dem Klang bewegen'),'fr':('Arrangez vos sons en un morceau','Des visuels qui bougent avec le son'),
 'ko':('만든 소리를 배치해 곡으로','소리에 따라 움직이는 영상'),'zh':('把声音排列成曲子','随声音而动的影像')}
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
