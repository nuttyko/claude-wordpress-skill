import sys
from pathlib import Path
from datetime import date
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import wp_api


def resize_and_rename(src_path: str, section: str, width: int, height: int, target_date: str = None) -> Path:
    """
    画像をリサイズしてリネームする。
    命名規則: {section}-{YYYYMMDD}-{width}x{height}.{ext}

    target_date must be YYYYMMDD string if provided (8 digits).
    """
    src = Path(src_path)
    if not src.exists():
        raise FileNotFoundError(f"画像が見つかりません: {src_path}")

    # Validate target_date format if provided
    if target_date is not None:
        if not (isinstance(target_date, str) and len(target_date) == 8 and target_date.isdigit()):
            raise ValueError(f"target_date must be YYYYMMDD format (8 digits), got: {target_date}")

    date_str = target_date or date.today().strftime("%Y%m%d")
    ext = src.suffix.lower()
    new_name = f"{section}-{date_str}-{width}x{height}{ext}"
    out_path = src.parent / new_name

    # Wrap Image.open() in try/except for corrupted image handling
    try:
        with Image.open(src) as img:
            # Convert RGBA to RGB for JPG, keep other formats as-is
            img = img.convert("RGB") if ext in (".jpg", ".jpeg") else img
            resized = img.resize((width, height), Image.LANCZOS)

            # Format-specific save with appropriate parameters
            if ext in (".jpg", ".jpeg"):
                resized.save(out_path, format='JPEG', quality=90)
            elif ext == ".png":
                resized.save(out_path, format='PNG')
            elif ext == ".gif":
                resized.save(out_path, format='GIF')
            elif ext == ".webp":
                resized.save(out_path, format='WEBP', quality=90)
            else:
                # Fallback for other formats
                resized.save(out_path)
    except Exception as e:
        print(f"エラー: 画像が破損しているか読み込めません: {src_path}")
        raise

    print(f"リサイズ完了: {src.name} → {new_name}")
    return out_path


def process_and_upload(src_path: str, section: str, width: int, height: int, target_date: str = None) -> dict:
    """
    画像をリサイズ・リネームしてWordPressにアップロードする。
    アップロード済みのメディアID・URLを返す。
    """
    out_path = resize_and_rename(src_path, section, width, height, target_date)
    print(f"アップロード中: {out_path.name} ...")
    result = wp_api.upload_media(str(out_path))
    print(f"アップロード完了: {result['url']}")
    return result


def process_and_upload_multiple(file_paths: list, section: str, width: int, height: int, target_date: str = None) -> list:
    """
    複数画像を一括でリサイズ・アップロードする。
    """
    results = []
    for path in file_paths:
        result = process_and_upload(path, section, width, height, target_date)
        results.append(result)
    return results
