# ぷにっとToDo — Androidアプリ

Web版の ぷにっとToDo を、そのまま Android アプリにしたプロジェクトです（Capacitor 8）。
ストアには出さず、自分のスマホに直接入れる前提です。

## アプリ版で変わったこと

- 書体をアプリの中に同梱しているので、ネットにつながっていなくても見た目が崩れません。
- 振動はスマホのバイブ機能（Haptics）を使います。完了したときだけ「成功」の振動になります。
- 上のステータスバーを黒に揃えています。
- スマホの「戻る」で、テーマ設定 → 追加シート → ダイヤル → 上まで開いたトレイ、の順に閉じます。何も開いていなければアプリを最小化します。
- アイコンと起動画面は黒地に「01.」です（`tools/make_icons.py` で作り直せます）。

注意: 予定はスマホの中（アプリ内）に保存されます。claude.ai で使っていたWeb版の予定は引き継がれません。

## 自動アップデート

- アプリは起動したとき（とアプリに戻ったとき）に、GitHub の最新リリースの `version.json` を確認します。
- 新しい版があれば裏でダウンロードし、「UPDATE READY」のお知らせを出します。次にアプリを開いたときから新しい版になります。
- 画面や動きの変更は、`main` にアップロードするだけで自動で届きます（APK の入れ直しは不要）。
- アイコン・権限・プラグインなど Android 側を変えたときだけ、新しい APK を入れ直してください。
- 最新の APK はいつでも https://github.com/punimango/-ToDo/releases/latest/download/punitto-todo.apk から取れます。

## APK の作り方

### A. GitHub で自動ビルド（PCに何も入れなくてよい）

1. GitHub に新しいリポジトリを作り（非公開でOK）、このフォルダの中身をアップロードします。
   `node_modules` は入れなくて大丈夫です（`.gitignore` で除外済み）。
2. アップロードすると **Actions** タブで「Build APK」が自動で動きます（5〜10分）。
3. 終わったら、その実行結果のページ下部の **Artifacts** から `punitto-todo-apk` をダウンロードします。
4. zip を開くと `app-debug.apk` が入っています。スマホで開くとインストールできます。
   初回は「提供元不明のアプリ」のインストールを、使ったアプリ（ChromeやFilesなど）に許可してください。

更新するときは、変更をアップロードし直すと新しい APK ができます。
毎回同じ鍵（`android/app/debug.keystore`）で署名するので、上書きインストールでき、予定は消えません。

### B. PC の Android Studio でビルド

1. Node.js 24 以上と Android Studio を入れます。
2. このフォルダで `npm install` → `npx cap sync android` を実行します。
3. `npx cap open android` で Android Studio が開きます。
4. スマホを USB でつないで（開発者オプションで USB デバッグをオン）、▶ 実行ボタンを押すと入ります。
   APK だけ欲しいときは メニュー Build → Build App Bundle(s) / APK(s) → Build APK(s)。

## 中身

- `www/index.html` … アプリ本体（Web版と同じ。フォントだけローカル）
- `www/fonts/` … 同梱フォント（Anton / Space Grotesk / Zen Kaku Gothic New, SIL OFL）
- `android/` … Android プロジェクト
- `.github/workflows/build-apk.yml` … GitHub で APK を作る設定
- `tools/make_icons.py` … アイコンと起動画面を作るスクリプト

### 版番号について
GitHub Actions の実行番号がそのまま版番号になり、APKの versionCode と自動アップデートの版の両方に使われます。設定シートの「APP v番号」を押すと、その場で更新を確認できます。版情報(version.json)にはzipのSHA-256(checksum)が必要です。
