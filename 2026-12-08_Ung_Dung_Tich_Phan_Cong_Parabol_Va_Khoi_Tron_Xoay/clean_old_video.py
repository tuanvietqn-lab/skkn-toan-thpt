import os
import re

path = os.path.join(os.getcwd(), "index.html")
if not os.path.isfile(path):
    print("[ERROR] Không tìm thấy index.html")
    raise SystemExit(1)

with open(path, "r", encoding="utf-8") as f:
    html = f.read()

# Xóa mọi thẻ <iframe ... youtube ...> hoặc <div ...><iframe ... youtube ...></div> còn sót sau .video-util
new_html, count = re.subn(
    r'(<div\s+class=["\']video-util["\']>.*?</div>)\s*.*?(?=<(?:section|div)\s+class=["\'](?:card|problem-box)["\']|\s*<h[23][^>]*>\s*3\.)',
    r'\1\n  </section>\n\n  ',
    html,
    count=1,
    flags=re.IGNORECASE | re.DOTALL,
)

# Dự phòng: nếu chỉ có thẻ <iframe> YouTube lẻ
if count == 0:
    new_html, count = re.subn(
        r'<div[^>]*>\s*<iframe[^>]*youtube[^>]*>.*?</iframe>\s*</div>',
        '',
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )

if count > 0 and new_html != html:
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_html)
    print(f"[OK] Đã xóa sạch phần video YouTube cũ còn sót ({count} vị trí).")
else:
    print("[INFO] Không thấy phần YouTube cũ cần xóa (hoặc cấu trúc thẻ khác). Bạn có thể gửi đoạn HTML từ <h2>2. đến <h2>3. để tôi cắt chính xác.")