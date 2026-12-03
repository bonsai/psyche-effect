# サイケエフェクト

写真・動画にサイケデリックな波動エフェクトをかけて、パラメータをいじりながら WebM 動画として書き出す Web エディター。
土台は「サイケ波動エディター」（モジュラー方式の WebGL エフェクトエディター）で、こちらは動画書き出しを前面に出した版。

## ファイル

- `index.html` ― 本体。単一HTMLファイル（外部ライブラリ・CDN不使用、素のJS + WebGL）。
  サンプル画像（虹の綱）は base64 で埋め込み済みなので、オフラインでもそのまま開ける。
- `wrangler.toml` ― Cloudflare Pages 用の最小設定（プロジェクト名と出力フォルダのみ）。
- `works/psyche-minyo/` ― 作品「サイケ民謡」（民謡のボーンデータから生成したグラフィックのみの映像、本編 mp4・サムネイル・生成スクリプト・README）。2026-12-03 に bonsai/open-minyo から移転。
- プレビュー用コピー: `~/workspace/your_files/psyche-effect/index.html`

## 使い方

1. `index.html` をブラウザで開く（サンプル画像「虹の綱」がエフェクト付きで表示される）。
2. 「画像 / 動画を選ぶ」またはドラッグ＆ドロップで自分の素材を読み込む。動画は再生しながらエフェクトがかかる。
3. プリセット（虹波動（標準）／ゆらぎ弱め／サイケ強め／モノクロ波動）とモジュールチェーンのスライダーで調整。
   モジュールの追加・削除・並び替え・ON/OFF、「一つ前にもどる」（アンドゥ）、「初期化」が使える。
4. 書き出し：「WebM動画を録画」（録画時間は 3／5／10 秒、初期値は10秒）で動画に。現在のフレームを PNG で保存もできる。

## Cloudflare Pages へ公開（TOY＝Windows PC で実行）

ビルド不要。`index.html` がそのまま公開ファイルになる。auth（ログイン）は TOY で行う。

### 方法A：wrangler コマンドでデプロイ

このフォルダ（`psyche-effect`）を TOY に置いて、そのフォルダでコマンドプロンプト／PowerShell を開き：

```bat
:: 初回のみログイン（ブラウザが開くので Cloudflare アカウントで承認する）
npx wrangler login

:: デプロイ（このフォルダごと公開）
npx wrangler pages deploy . --project-name psyche-effect
```

- 初回実行時は「プロジェクトを作成しますか？」という趣旨の確認（Create a new project?）が出るので、そのまま進める（Yes）。
- 成功すると `https://psyche-effect.pages.dev` のような URL が発行される。
- 2回目以降は同じコマンドで再デプロイ（更新）できる。`wrangler.toml` があるのでプロジェクト名の指定は省略してもよい。

### 方法B：ダッシュボードへドラッグ＆ドロップ

1. Cloudflare ダッシュボード → 「Workers & Pages」→「Create application」→「Pages」→「Upload assets」。
2. プロジェクト名に `psyche-effect` を入れて、`index.html` をドラッグ＆ドロップ（またはこのフォルダごとアップロード）。
3. 「Deploy site」で公開。更新時は同じプロジェクトで「Create deployment」から新しい `index.html` を上げ直す。

## 備考

- 動画書き出しは `canvas.captureStream` + `MediaRecorder` の WebM 形式。ブラウザによっては未対応の場合がある（Chrome / Edge / Firefox で動作）。
- 処理解像度はソースの実寸（幅は最大 1280px に制限）。
- 動画ソースを録画するときは、録画ボタンを押した時点でソース動画を先頭から再生し直して同期させる。

## LINE（LIFF）公開

LINE（LIFF）公開は LIFF公開手順.md 参照。
