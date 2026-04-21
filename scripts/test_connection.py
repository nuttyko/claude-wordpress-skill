import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import wp_api

def main():
    if not wp_api.WP_URL:
        print("エラー: .env ファイルが設定されていません")
        print(f"  {Path(__file__).parent.parent / '.env'} を作成してください")
        print("  テンプレート: .env.template を参照")
        sys.exit(1)

    print(f"接続先: {wp_api.WP_URL}")
    print("投稿一覧を取得中...")
    try:
        posts = wp_api.get_posts(count=3)
        print(f"成功！直近の投稿 {len(posts)} 件:")
        for p in posts:
            print(f"  [{p['status']}] {p['title']}")
        print("\n固定ページ一覧を取得中...")
        pages = wp_api.get_pages()
        print(f"固定ページ {len(pages)} 件:")
        for p in pages:
            print(f"  ID:{p['id']} {p['title']}")
        print("\n✓ 接続OK")
    except Exception as e:
        print(f"✗ エラー: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
