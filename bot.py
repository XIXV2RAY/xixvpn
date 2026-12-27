#!/usr/bin/env python3
"""
ربات ارسال خودکار کانفیگ‌های V2Ray به کانال تلگرام
هر ۵ ساعت از طریق GitHub Actions اجرا می‌شود.
"""

import os
import sys
import json
import requests
from pathlib import Path

# ==================== تنظیمات ====================
FILE_NAME = "ایران آزاد @XIXVPN.txt"
TUTORIAL_LINK = "https://t.me/xixtot/96"
DOKME_FILE = "dokme"

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")  # عددی، مثل -100xxxxxxxxxx
SOURCE_URL = os.getenv("SOURCE_URL")   # لینک فایل منبع (در Secrets)


def get_button_info() -> tuple[str, str]:
    """خواندن نام و لینک دکمه شیشه‌ای از فایل dokme"""
    path = Path(DOKME_FILE)
    if not path.exists():
        return "ایران آزاد", "https://t.me/XIXVPN"
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    name = lines[0].strip() if len(lines) >= 1 else "ایران آزاد"
    link = lines[1].strip() if len(lines) >= 2 else "https://t.me/XIXVPN"
    return name, link


def download_source() -> str:
    """دانلود فایل منبع و برگرداندن محتوای آن"""
    print("در حال دانلود از منبع...")
    resp = requests.get(SOURCE_URL, timeout=60)
    resp.raise_for_status()
    content = resp.text
    print(f"دانلود موفق — حجم: {len(content.encode('utf-8'))} بایت")
    return content


def count_configs(content: str) -> int:
    """شمارش تعداد کانفیگ‌های غیرخالی"""
    count = 0
    for line in content.splitlines():
        line = line.strip()
        if line and (
            line.startswith("ss://")
            or line.startswith("vmess://")
            or line.startswith("vless://")
            or line.startswith("trojan://")
            or line.startswith("ssr://")
            or line.startswith("hysteria")
            or line.startswith("hy2://")
            or line.startswith("tuic://")
        ):
            count += 1
    return count


def build_caption(config_count: int) -> str:
    """ساخت کپشن دقیقاً مطابق پست قبلی"""
    return (
        f"تعداد کانفیگ ها: {config_count}\n\n"
        f"[آموزش استفاده از فایل]({TUTORIAL_LINK})\n\n"
        f"هر ۵ ساعت مجموعه کانفیگ فعال"
    )


def send_document(file_path: Path, caption: str, button_text: str, button_url: str):
    """ارسال فایل به کانال با دکمه شیشه‌ای"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument"

    # Inline keyboard (دکمه شیشه‌ای)
    reply_markup = {
        "inline_keyboard": [
            [{"text": button_text, "url": button_url}]
        ]
    }

    with open(file_path, "rb") as f:
        files = {"document": (file_path.name, f)}
        data = {
            "chat_id": CHANNEL_ID,
            "caption": caption,
            "parse_mode": "Markdown",
            "reply_markup": json.dumps(reply_markup),
        }

        print("در حال ارسال به کانال...")
        resp = requests.post(url, data=data, files=files, timeout=120)
        resp.raise_for_status()
        result = resp.json()
        if not result.get("ok"):
            raise RuntimeError(f"خطای تلگرام: {result}")
        print("ارسال موفق!")
        return result


def main():
    if not BOT_TOKEN or not CHANNEL_ID or not SOURCE_URL:
        print("خطا: BOT_TOKEN و CHANNEL_ID و SOURCE_URL باید در Secrets تنظیم شوند.")
        sys.exit(1)

    # دانلود
    content = download_source()
    config_count = count_configs(content)
    print(f"تعداد کانفیگ‌ها: {config_count}")

    # ذخیره فایل با نام فارسی
    file_path = Path(FILE_NAME)
    file_path.write_text(content, encoding="utf-8")
    size_kb = file_path.stat().st_size / 1024
    print(f"فایل ذخیره شد: {file_path} ({size_kb:.1f} KB)")

    # دکمه
    button_text, button_url = get_button_info()
    print(f"دکمه: {button_text} → {button_url}")

    # کپشن
    caption = build_caption(config_count)

    # ارسال
    send_document(file_path, caption, button_text, button_url)

    print("تمام!")


if __name__ == "__main__":
    main()
