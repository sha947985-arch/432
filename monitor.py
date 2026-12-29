import os
import time
import io
import requests
from PIL import ImageGrab

# ================= НАСТРОЙКИ =================
BOT_TOKEN = "8865847420:AAEMkiEeZ1j_2oBJBiyfVPW_1WKFMhI3Hco"
CHAT_ID = "-1004391078050"
SCREENSHOT_INTERVAL = 300  # секунд между скриншотами
# ============================================

API = f"https://api.telegram.org/bot{BOT_TOKEN}"

def send_screenshot(img_bytes: bytes, caption: str = "📸 Скриншот ПК"):
    boundary = "----TiffanyBoundary"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="chat_id"\r\n\r\n{CHAT_ID}\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="photo"; filename="screen.jpg"\r\n'
        f"Content-Type: image/jpeg\r\n\r\n"
    ).encode() + img_bytes + f"\r\n--{boundary}--\r\n".encode()

    try:
        r = requests.post(
            f"{API}/sendPhoto",
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            timeout=20,
        )
        if r.status_code == 200:
            print("✅ Скриншот отправлен")
            return True
        print(f"❌ Ошибка отправки: {r.status_code}", r.text)
        return False
    except Exception as e:
        print("❌ Ошибка при отправке:", e)
        return False

def take_and_send_screenshot():
    try:
        img = ImageGrab.grab()
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=60)
        send_screenshot(buf.getvalue())
    except Exception as e:
        print("❌ Ошибка скриншота:", e)

def main():
    print("🚀 Запущен мониторинг...")
    # первый кадр сразу, потом по интервалу
    take_and_send_screenshot()
    while True:
        time.sleep(SCREENSHOT_INTERVAL)
        take_and_send_screenshot()

if __name__ == "__main__":
    main()
