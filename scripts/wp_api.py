import os
import requests
from pathlib import Path
from dotenv import load_dotenv
from json import JSONDecodeError

load_dotenv(Path(__file__).parent.parent / ".env")

WP_URL = os.getenv("WP_URL", "").rstrip("/")
WP_USER = os.getenv("WP_USER", "")
WP_APP_PASSWORD = os.getenv("WP_APP_PASSWORD", "")


def _auth():
    return (WP_USER, WP_APP_PASSWORD)


def _api(path):
    return f"{WP_URL}/wp-json/wp/v2/{path}"


def upload_media(image_path: str) -> dict:
    """画像をWordPressメディアライブラリにアップロードする"""
    image_path = Path(image_path)
    # Support .jpg, .jpeg, .png, .gif, .webp
    suffix = image_path.suffix.lower()
    if suffix in (".jpg", ".jpeg"):
        mime = "image/jpeg"
    elif suffix == ".png":
        mime = "image/png"
    elif suffix == ".gif":
        mime = "image/gif"
    elif suffix == ".webp":
        mime = "image/webp"
    else:
        mime = "image/png"  # default fallback

    with open(image_path, "rb") as f:
        response = requests.post(
            _api("media"),
            auth=_auth(),
            headers={"Content-Disposition": f'attachment; filename="{image_path.name}"',
                     "Content-Type": mime},
            data=f.read(),
            timeout=30,
        )
    response.raise_for_status()
    try:
        data = response.json()
    except JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from media upload: {e}")
    return {"id": data["id"], "url": data["source_url"], "filename": image_path.name}


def create_post(title: str, content: str, status: str = "draft", featured_media_id: int = None) -> dict:
    """お知らせ（投稿）を新規作成する"""
    payload = {"title": title, "content": content, "status": status}
    if featured_media_id:
        payload["featured_media"] = featured_media_id
    response = requests.post(
        _api("posts"),
        auth=_auth(),
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    try:
        data = response.json()
    except JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from create_post: {e}")
    return {"id": data["id"], "url": data["link"], "status": data["status"]}


def update_post(post_id: int, title: str = None, content: str = None, status: str = None) -> dict:
    """既存の投稿を更新する"""
    payload = {}
    if title:
        payload["title"] = title
    if content:
        payload["content"] = content
    if status:
        payload["status"] = status

    if not payload:
        raise ValueError("update_post() requires at least one field: title, content, or status")

    response = requests.post(
        _api(f"posts/{post_id}"),
        auth=_auth(),
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    try:
        data = response.json()
    except JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from update_post: {e}")
    return {"id": data["id"], "url": data["link"], "status": data["status"]}


def get_pages(search: str = "") -> list:
    """固定ページを検索して一覧を返す"""
    params = {"per_page": 50}
    if search:
        params["search"] = search
    response = requests.get(
        _api("pages"),
        auth=_auth(),
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    try:
        pages_data = response.json()
    except JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from get_pages: {e}")
    return [{"id": p["id"], "title": p["title"]["rendered"], "url": p["link"]} for p in pages_data]


def update_page(page_id: int, title: str = None, content: str = None) -> dict:
    """固定ページを更新する"""
    payload = {}
    if title:
        payload["title"] = title
    if content:
        payload["content"] = content

    if not payload:
        raise ValueError("update_page() requires at least one field: title or content")

    response = requests.post(
        _api(f"pages/{page_id}"),
        auth=_auth(),
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    try:
        data = response.json()
    except JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from update_page: {e}")
    return {"id": data["id"], "url": data["link"]}


def get_posts(count: int = 10) -> list:
    """最近の投稿一覧を取得する"""
    response = requests.get(
        _api("posts"),
        auth=_auth(),
        params={"per_page": count},
        timeout=30,
    )
    response.raise_for_status()
    try:
        posts_data = response.json()
    except JSONDecodeError as e:
        raise ValueError(f"Invalid JSON response from get_posts: {e}")
    return [{"id": p["id"], "title": p["title"]["rendered"], "status": p["status"], "url": p["link"]} for p in posts_data]
