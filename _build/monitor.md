# SSAのライブ出力を確認する

全体音量の初期値は100%。SSAの演奏とエフェクト、ルーパー、DAWWの再生と試聴が合流した後に、ひとつのフェーダーと最終リミッターを通る。AXIOM VISIONと画面上のメーターはリミッターの後の `studio.monitor` から取得する。送信処理でスピーカーへの接続を増やさない。

ループやDAWWの録音は再帰録音を防ぐため、演奏のエフェクト直後の `studio.limTrim` から分ける。ここは全体音量より前にある。**ミュート中でも録音中のトラックには演奏が記録される。** DAWWの一節を素材化するときも一時的な試聴音量を焼き込まない。ライブ出力の上限は保存素材やWAV書き出しには適用されない。

## 再生成時に確認すること

非公開ソースからページを置き換える場合、`index.html` 内の mix、studio、audio、ルーパー、DAWW、shelf の変更を維持する。`wire_axiom_link.py` の接続先は `studio.monitor`。旧版の起動時にゲインを1へ戻す処理を再導入しない。

ローカルで `python3 -m http.server 8757 --bind 127.0.0.1` を起動し、ChromiumとPython版Playwrightで実行する。

```sh
python3 -B _build/test_output_safety.py
python3 -B _build/test_shelf.py
python3 -B _build/test_daww_loop.py
python3 -B _build/test_offline.py
```

基準版 `fa30d6f` では、全体音量を0にしても98 Hzのループ単独のモノラル測定値が0.05439だった。修正後は0、全体音量20%で0.01088。音声コンテキストの休止・再開後も0.01088。44.1、48、96 kHzで左右のサンプルピークが最大−3.000 dBFS、弱音は0.1000に復帰した。

この試験では外部のPAに音を出していない。機器側のゲインや連続出力、再構成ピーク、実際の音圧には別途調整が必要。実機の確認は会場ミキサーを絞って始める。
