# -*- coding: utf-8 -*-
"""
Script tự động chèn nút chuyển chế độ Sáng (Light Mode) tối ưu chiếu TV lớp học
vào các file index.html trong kho SKKN Toán THPT.
- MẶC ĐỊNH: Giữ nguyên nền tối gốc.
- Khi bấm nút "Chuyển sáng (TV)" ở góc dưới bên phải -> đổi sang nền trắng, chữ đen đậm.
  (Tự động quét và đổi cả các hộp đề bài, yêu cầu, nút tab, thẻ <a> có nền tối dùng class lạ hoặc inline style.)

Cách dùng:
1. Chép file này vào thư mục gốc của repo (nơi chứa lessons.json và các thư mục bài học).
2. Mở Terminal / CMD tại thư mục đó và chạy:
       python chuyen_giao_dien_sang.py
3. Script tự động tạo bản sao lưu (index.html.bak) trước khi sửa (nếu chưa có).
   Nếu muốn khôi phục lại toàn bộ bản gốc, chạy:
       python chuyen_giao_dien_sang.py --restore
"""

import os
import sys
import shutil
from pathlib import Path

MARKER_START = "<!-- SKKN_TV_LIGHT_THEME_START -->"
MARKER_END = "<!-- SKKN_TV_LIGHT_THEME_END -->"

INJECT_BLOCK = f"""{MARKER_START}
<style id="skkn-tv-light-theme">
  /* Chế độ Sáng (chỉ bật khi người dùng nhấn nút chuyển) */
  html.skkn-light {{
    color-scheme: light !important;
  }}
  html.skkn-light body {{
    background: #f4f7fb !important;
    color: #0f172a !important;
  }}

  /* Ép nền sáng cho các thẻ khung / card / panel / đáp án / hộp đề bài / tab */
  html.skkn-light body > div,
  html.skkn-light main,
  html.skkn-light section,
  html.skkn-light aside,
  html.skkn-light header,
  html.skkn-light footer,
  html.skkn-light article,
  html.skkn-light nav,
  html.skkn-light .card,
  html.skkn-light .panel,
  html.skkn-light .box,
  html.skkn-light .sidebar,
  html.skkn-light .container,
  html.skkn-light [class*="card"],
  html.skkn-light [class*="panel"],
  html.skkn-light [class*="question"],
  html.skkn-light [class*="quiz"],
  html.skkn-light [class*="option"],
  html.skkn-light [class*="choice"],
  html.skkn-light [class*="answer"],
  html.skkn-light [class*="problem"],
  html.skkn-light [class*="callout"],
  html.skkn-light [class*="highlight"],
  html.skkn-light [class*="req"],
  html.skkn-light [class*="task"],
  html.skkn-light [class*="tab"],
  html.skkn-light [class*="pill"],
  html.skkn-light [class*="badge"],
  html.skkn-light [class*="bg-slate-9"],
  html.skkn-light [class*="bg-slate-8"],
  html.skkn-light [class*="bg-slate-7"],
  html.skkn-light [class*="bg-gray-9"],
  html.skkn-light [class*="bg-gray-8"],
  html.skkn-light [class*="bg-gray-7"],
  html.skkn-light [class*="bg-zinc-9"],
  html.skkn-light [class*="bg-zinc-8"],
  html.skkn-light [class*="bg-neutral-9"],
  html.skkn-light [class*="bg-neutral-8"],
  html.skkn-light .skkn-dark-box-fixed {{
    background-color: #ffffff !important;
    background-image: none !important;
    border-color: #cbd5e1 !important;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05) !important;
  }}

  /* Ô lựa chọn trắc nghiệm / label đáp án / nút / link dạng tab */
  html.skkn-light label,
  html.skkn-light button:not(#skkn-theme-toggle),
  html.skkn-light nav a,
  html.skkn-light [class*="btn"],
  html.skkn-light a.skkn-dark-box-fixed {{
    background-color: #f1f5f9 !important;
    color: #0f172a !important;
    border-color: #94a3b8 !important;
  }}
  html.skkn-light label:hover,
  html.skkn-light button:not(#skkn-theme-toggle):hover,
  html.skkn-light nav a:hover,
  html.skkn-light [class*="btn"]:hover,
  html.skkn-light a.skkn-dark-box-fixed:hover {{
    background-color: #e2e8f0 !important;
  }}

  /* Ép toàn bộ chữ sang màu đen đậm để đọc rõ trên TV */
  html.skkn-light,
  html.skkn-light body,
  html.skkn-light div,
  html.skkn-light p,
  html.skkn-light span,
  html.skkn-light strong,
  html.skkn-light b,
  html.skkn-light em,
  html.skkn-light i,
  html.skkn-light label,
  html.skkn-light li,
  html.skkn-light td,
  html.skkn-light th,
  html.skkn-light h1,
  html.skkn-light h2,
  html.skkn-light h3,
  html.skkn-light h4,
  html.skkn-light h5,
  html.skkn-light h6,
  html.skkn-light a,
  html.skkn-light code,
  html.skkn-light [class*="text-white"],
  html.skkn-light [class*="text-slate-"],
  html.skkn-light [class*="text-gray-"],
  html.skkn-light [class*="text-zinc-"],
  html.skkn-light [class*="text-neutral-"] {{
    color: #0f172a !important;
  }}

  /* Giữ màu xanh lá / xanh dương đậm dễ nhìn cho tiêu đề phần */
  html.skkn-light [class*="text-emerald"],
  html.skkn-light [class*="text-green"] {{
    color: #047857 !important;
  }}
  html.skkn-light [class*="text-blue"],
  html.skkn-light [class*="text-sky"],
  html.skkn-light [class*="text-cyan"] {{
    color: #0369a1 !important;
  }}

  /* Đảo màu nền canvas / svg 3D sang sáng, giữ sắc độ trục rõ nét */
  html.skkn-light canvas,
  html.skkn-light svg {{
    filter: invert(0.92) hue-rotate(180deg) saturate(1.25) contrast(1.05);
    border-radius: 10px;
  }}

  /* Ô nhập liệu */
  html.skkn-light input:not([type="radio"]):not([type="checkbox"]),
  html.skkn-light select,
  html.skkn-light textarea {{
    background-color: #ffffff !important;
    color: #0f172a !important;
    border-color: #94a3b8 !important;
  }}

  /* Bảng kẻ nét rõ */
  html.skkn-light table,
  html.skkn-light tr,
  html.skkn-light td,
  html.skkn-light th {{
    border-color: #cbd5e1 !important;
  }}

  /* Nút bật/tắt Sáng - Tối nổi ở góc phải dưới */
  #skkn-theme-toggle {{
    position: fixed;
    right: 16px;
    bottom: 16px;
    z-index: 999999;
    padding: 8px 14px;
    border-radius: 999px;
    border: 1px solid #475569;
    background: #1e293b;
    color: #f8fafc;
    font: 600 13px/1 system-ui, -apple-system, sans-serif;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.25);
    cursor: pointer;
    transition: transform 0.15s ease, background 0.15s ease;
  }}
  #skkn-theme-toggle:hover {{
    transform: translateY(-1px);
  }}
  html.skkn-light #skkn-theme-toggle {{
    background: #ffffff !important;
    color: #0f172a !important;
    border-color: #94a3b8 !important;
  }}
</style>
<script id="skkn-tv-light-script">
  (function () {{
    var KEY = 'skkn_tv_theme';
    var root = document.documentElement;
    // Mặc định là 'dark' (giữ nguyên nền tối gốc), khi nào cần mới bật 'light'
    var saved = localStorage.getItem(KEY) || 'dark';
    if (saved === 'light') {{
      root.classList.add('skkn-light');
    }} else {{
      root.classList.remove('skkn-light');
    }}

    // Tự động tìm mọi thẻ (kể cả a, button, li, nav) có nền tối còn sót lại
    function fixRemainingDarkBoxes() {{
      if (!root.classList.contains('skkn-light')) return;
      var els = document.querySelectorAll('div, section, article, aside, p, span, a, button, li, nav');
      for (var i = 0; i < els.length; i++) {{
        var el = els[i];
        if (el.id === 'skkn-theme-toggle' || el.classList.contains('skkn-dark-box-fixed')) continue;
        var st = window.getComputedStyle(el);
        var bg = st.backgroundColor;
        var m = bg && bg.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
        if (m) {{
          var a = m[4] !== undefined ? parseFloat(m[4]) : 1;
          if (a >= 0.4) {{
            var r = parseInt(m[1], 10), g = parseInt(m[2], 10), b = parseInt(m[3], 10);
            var lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
            if (lum < 0.42) {{
              el.classList.add('skkn-dark-box-fixed');
            }}
          }}
        }}
      }}
    }}

    function mountBtn() {{
      if (document.getElementById('skkn-theme-toggle')) return;
      var btn = document.createElement('button');
      btn.id = 'skkn-theme-toggle';
      btn.type = 'button';
      function sync() {{
        var isLight = root.classList.contains('skkn-light');
        btn.textContent = isLight ? '🌙 Chuyển tối' : '☀️ Chuyển sáng (TV)';
        if (isLight) setTimeout(fixRemainingDarkBoxes, 30);
      }}
      btn.addEventListener('click', function () {{
        root.classList.toggle('skkn-light');
        localStorage.setItem(KEY, root.classList.contains('skkn-light') ? 'light' : 'dark');
        sync();
      }});
      sync();
      document.body.appendChild(btn);
    }}
    if (document.readyState === 'loading') {{
      document.addEventListener('DOMContentLoaded', mountBtn);
    }} else {{
      mountBtn();
    }}
  }})();
</script>
{MARKER_END}"""


def restore_backups(base_dir: Path) -> None:
    count = 0
    for bak in base_dir.rglob("index.html.bak"):
        target = bak.with_suffix("")  # bỏ .bak
        shutil.copy2(bak, target)
        bak.unlink()
        print(f"[Khôi phục] {target}")
        count += 1
    print(f"Hoàn tất! Đã khôi phục {count} file.")


def inject_theme(html_path: Path) -> str:
    content = html_path.read_text(encoding="utf-8", errors="ignore")

    # Đã từng chèn -> cập nhật lại block mới nhất
    if MARKER_START in content and MARKER_END in content:
        start = content.index(MARKER_START)
        end = content.index(MARKER_END) + len(MARKER_END)
        new_content = content[:start] + INJECT_BLOCK + content[end:]
        html_path.write_text(new_content, encoding="utf-8")
        return "updated"

    # Tạo file backup lần đầu tiên
    bak_path = html_path.with_name(html_path.name + ".bak")
    if not bak_path.exists():
        shutil.copy2(html_path, bak_path)

    # Chèn trước </body> (hoặc cuối file nếu không có)
    lower = content.lower()
    idx = lower.rfind("</body>")
    if idx != -1:
        new_content = content[:idx] + "\n" + INJECT_BLOCK + "\n" + content[idx:]
    else:
        new_content = content + "\n" + INJECT_BLOCK + "\n"

    html_path.write_text(new_content, encoding="utf-8")
    return "injected"


def main():
    base_dir = Path(".").resolve()
    if "--restore" in sys.argv:
        restore_backups(base_dir)
        return

    # Chỉ quét các file index.html nằm trong thư mục bài học (bỏ qua file index.html ở gốc nếu là trang chủ)
    files = sorted(
        p for p in base_dir.rglob("index.html")
        if p.parent != base_dir and ".git" not in p.parts
    )

    if not files:
        print("Không tìm thấy file index.html nào trong các thư mục con.")
        return

    injected, updated = 0, 0
    for f in files:
        status = inject_theme(f)
        if status == "injected":
            injected += 1
        else:
            updated += 1
        print(f"[{status.upper():8s}] {f.relative_to(base_dir)}")

    print(f"\nXong! Đã chèn mới: {injected} file | Cập nhật lại: {updated} file.")
    print("Mẹo: Nếu muốn quay lại bản gốc, chạy: python chuyen_giao_dien_sang.py --restore")


if __name__ == "__main__":
    main()
