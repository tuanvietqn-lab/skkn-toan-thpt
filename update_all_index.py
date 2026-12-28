import os
import re

TARGETS = [
    "2026-12-18_Toi_Uu_Mang_Dan_Nuoc_Hinh_Thang",
    "2026-12-24_Toi_Uu_The_Tich_Hinh_Chop_Tu_Giac_Deu",
    "2026-12-24_Toi_Uu_The_Tich_Hinh_Non_Noi_Tiep_Hinh_Cau",
    "2026-12-25_Ung_Dung_Tich_Phan_Chuyen_Dong_Tau_Metro",
    "2026-12-25_Ung_Dung_Tich_Phan_The_Tich_Nhien_Lieu_Bon_Tru_Nam_Ngang",
]

ENTRY_TOTAL = "entry.180077858"

def make_inject(body_var):
    return f"""
      // --- TỰ ĐỘNG GỬI TỔNG ĐIỂM (THANG 10) TRƯỚC KHI FETCH ---
      try {{
        let _score = null;
        if (typeof totalScore !== "undefined") _score = Number(totalScore);
        else if (typeof score !== "undefined") _score = Number(score);
        else if (typeof part1Score !== "undefined" && typeof part2Score !== "undefined" && typeof part3Score !== "undefined") {{
          _score = Number(part1Score) + Number(part2Score) + Number(part3Score);
        }}
        if (_score !== null && !Number.isNaN(_score)) {{
          const _sStr = _score.toFixed(1);
          const _tsEl = document.getElementById("entryTotalScore");
          if (_tsEl) _tsEl.value = _sStr;
          if (typeof {body_var} !== "undefined" && {body_var}.set) {{
            {body_var}.set("{ENTRY_TOTAL}", _sStr);
          }} else if (typeof {body_var} !== "undefined" && {body_var}.append) {{
            {body_var}.append("{ENTRY_TOTAL}", _sStr);
          }}
        }}
      }} catch (_err) {{}}
"""

def patch_file(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    if f'"{ENTRY_TOTAL}"' in text and ".set(" in text:
        return "Đã có sẵn lệnh gửi tổng điểm (bỏ qua)"

    # Bắt cả fetch(url, ...), fetch(FORM_ACTION, ...), fetch('https://...formResponse', ...)
    m = re.search(
        r'(\s*(?:await\s+)?fetch\s*\(\s*(?:FORM_ACTION|url|["\']https://docs\.google\.com/forms/[^"\']+formResponse["\'])\s*,\s*\{[\s\S]*?body\s*:\s*(\w+))',
        text
    )
    if not m:
        return "Không tìm thấy lệnh fetch()"

    body_var = m.group(2)
    new_text = text[:m.start()] + make_inject(body_var) + text[m.start():]
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_text)
    return f"Đã cập nhật thành công (body={body_var})"

for folder in TARGETS:
    idx = os.path.join(folder, "index.html")
    if os.path.isfile(idx):
        print(f"[{folder}] -> {patch_file(idx)}")
    else:
        print(f"[{folder}] -> Không tìm thấy file index.html")