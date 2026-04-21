---
name: wordpress
description: WordPressサイトの操作（お知らせ投稿・固定ページ編集・画像アップロード）。「お知らせを投稿して」「ページを更新して」「画像をアップして」などの指示で使用する。
---

# WordPress管理スキル

このスキルはWordPress REST APIを使いサイトを操作する。
スクリプトは `~/.claude/plugins/wordpress/scripts/` にある。

## 設定確認

`.env` が未作成の場合は先にセットアップを案内する:
```
~/.claude/plugins/wordpress/.env に以下を記入:
WP_URL=https://あなたのサイトURL.com
WP_USER=WordPressユーザー名
WP_APP_PASSWORD=アプリケーションパスワード
```

## 操作パターン

### 画像をリサイズしてアップロード

ユーザーの指示から以下を読み取る:
- 元画像のパス（絶対パスに変換）
- section名（menu / news / top など）
- サイズ（幅x高さ）

```bash
python3 -c "
import sys
sys.path.insert(0, '$HOME/.claude/plugins/wordpress/scripts')
from image_processor import process_and_upload
result = process_and_upload('元画像パス', 'section名', 幅, 高さ)
print(result)
"
```

### お知らせを投稿

```bash
python3 -c "
import sys
sys.path.insert(0, '$HOME/.claude/plugins/wordpress/scripts')
import wp_api
result = wp_api.create_post(
    title='タイトル',
    content='本文（HTML可）',
    status='draft',  # 'publish'で即公開
    featured_media_id=None  # アップロード済み画像のIDを指定
)
print(result)
"
```

### 固定ページを更新

```bash
python3 -c "
import sys
sys.path.insert(0, '$HOME/.claude/plugins/wordpress/scripts')
import wp_api
pages = wp_api.get_pages(search='ページ名キーワード')
print(pages)
# IDを確認してから更新:
# result = wp_api.update_page(page_id=123, content='新しい内容')
"
```

### 接続確認

```bash
python3 ~/.claude/plugins/wordpress/scripts/test_connection.py
```

## 注意事項

- `status='draft'` で下書き保存、`status='publish'` で即時公開
- 固定ページ更新は必ずページIDを確認してから実行する
- 画像アップロード後に返ってくる `id` をアイキャッチ画像のIDとして使用できる
