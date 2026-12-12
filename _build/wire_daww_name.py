#!/usr/bin/env python3
"""表記を「DAWW」に統一する（2026-12-12、オーナー「サウンドアーケオロジーから開いた時の画面が DAW になってるから DAWW ね」）。

ビルドのたびに最後に当てる（何度当てても同じ結果）。index.html と各言語の home.html の「DAW」を「DAWW」にする。
- 単語としての DAW だけ（DAW_KINDS・SAE_DAW_STRINGS などの名前、DAWW、base64 の中の文字列には触れない）。
- 画面の文・翻訳の辞書（キーと訳の両方）・aria-label・コメントが同じように変わるので、訳の対応は崩れない。
"""
import os, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = re.compile(r'(?<![A-Za-z0-9+/_=])DAW(?![A-Za-z0-9+/_=])')
total = 0
for p in [os.path.join(ROOT, 'index.html')] + sorted(glob.glob(os.path.join(ROOT, 'home.html')) + glob.glob(os.path.join(ROOT, '*', 'home.html'))):
    s = open(p, encoding='utf-8').read()
    t, n = PAT.subn('DAWW', s)
    if n:
        open(p, 'w', encoding='utf-8').write(t)
    total += n
    print(os.path.relpath(p, ROOT), n)
print('DAW → DAWW', total)
