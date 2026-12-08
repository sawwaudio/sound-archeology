# sound archeology

https://sawwaudio.github.io/sound-archeology/

**Play with sound wisdom — 音の叡智で遊ぶ**

著作権の切れた楽譜を読み、録音ピアノで鳴らし、構造を変奏するWeb楽器。このリポジトリは公開サイト（ビルド済みの1ファイル）だけを置く。ソースは非公開。

## サイトの多言語ページ
home.html・links.html は 8 言語（ja・en・es・pt・de・fr・ko・zh）。日本語はリポジトリ直下、ほかは `<言語>/home.html` と `<言語>/links.html`。文言は `_build/strings.py`、見た目は `_build/home.css`・`_build/links.css` を直して `python3 _build/site_i18n.py` で生成する（`_build/` は GitHub Pages では公開されない）。

## プラン
saww audio ecosystem と共通。FREE：聴く・聴き比べ・リールを作ってシェア／SEMI-PRO（US$5/月）：音の書き出し以外のすべて／PRO（US$9.99/月）：音の書き出し（WAV）と DAW も。アプリ内でのプラン切り替えは準備中。

## クレジット・権利
- 楽譜：各作品の版・浄書者・ライセンスは画面の曲ごとに表示（Mutopia Project、OpenScore ほか）。
- ピアノ音源：Alexander Holm · Salamander Grand Piano（Yamaha C5）· CC BY 3.0 https://creativecommons.org/licenses/by/3.0/
- MIDI パーサー：midi-file v1.2.4（Carter Thaxton）· MIT（LICENSE-midi-file.md）
- 音響エフェクトとドローン（SAE · saww audio ecosystem 由来）：© 2026 SAW SOUND LAB. All rights reserved. 無断での複製・再配布・改変はできません。
