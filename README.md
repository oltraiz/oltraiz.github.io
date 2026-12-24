# Oltraiz コーポレートサイト

GitHub Pages の公開対象は `docs/` です。閲覧にビルドやサーバーは不要です。
ローカルでは `docs/index.html` をブラウザーで開きます。

## 更新する場所

| 内容 | 編集するファイル |
| --- | --- |
| 会社情報、問い合わせ先のフォームURL | `src/company.json` |
| 日本語・英語の本文とメタ情報 | `src/templates/` と `src/templates/en/` |
| ヘッダー、フッター、ロゴ、旧URLの転送 | `src/partials/` |
| スタイルとブラウザー上の動作 | `docs/assets/css/site.css` と `docs/assets/js/site.js` |
| 画像・アイコン | `docs/assets/` 内の各ファイル（生成される logo-white.svg を除く） |
| 検索エンジン向けの設定 | `docs/sitemap.xml` と `docs/robots.txt` |

## 生成と確認

Python 3.10 以上の標準ライブラリだけを使います。リポジトリのルートで実行します。

```powershell
python build.py
python build.py --check
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

最初のコマンドで公開用のHTMLとロゴを生成し、CSSとJavaScriptの更新をURLに反映します。
2つ目は書き込みをせずに、生成漏れ・内部リンク・ページ内リンク・サイトマップの参照先を検査します。
最後のコマンドは任意です。http://127.0.0.1:8000/ で公開時に近い表示を確認し、Ctrl+Cで終了します。

`docs/` のHTMLは生成時に上書きされます。ページを追加・削除する場合は日英のテンプレート、共通ナビゲーション、サイトマップを併せて確認してください。不要になった生成済みHTMLは手動で削除します。

## 公開前の確認

- 日本語・英語の両方で表示、リンク、モバイルメニューを確認します。
- 問い合わせフォームは旧サイトのFormspree設定を引き継いでいます。管理画面で受信先と完了ページの設定を確認してください。ローカルからの送信も実際に届く可能性があります。
- ソースと生成した `docs/` を一緒にコミットします。GitHub Pages の公開元は main ブランチの /docs を想定しています。独自ドメインの設定は `docs/CNAME` にあります。
