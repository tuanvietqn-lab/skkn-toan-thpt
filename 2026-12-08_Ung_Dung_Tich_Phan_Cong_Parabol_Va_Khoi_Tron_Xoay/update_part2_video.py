import os
import re
import shutil

NEW_CSS = """
  .btn-primary{background:linear-gradient(135deg,#0284c7,#0d9488);color:#fff}
  .video-tabs{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:12px}
  .video-tab{background:#0b1220;color:#cbd5e1;border:1px solid #334155;border-radius:9px;padding:8px 14px;font-weight:600;font-size:.9rem;cursor:pointer}
  .video-tab.active{background:linear-gradient(135deg,#0284c7,#0d9488);color:#fff;border-color:transparent}
  .video-util{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-top:10px}
"""

VIDEO_BODY = """    <div class="video-tabs">
      <button type="button" class="video-tab active" data-src="./de_bai.html">🎬 Video Minh họa Đề bài</button>
      <button type="button" class="video-tab" data-src="./loi_giai.html">🧮 Video Lời giải chi tiết</button>
    </div>
    <div class="video-frame-wrap" style="width: 100%; overflow: hidden; border-radius: 12px; border: 1px solid #334155; background: #0b1324;">
      <iframe id="videoFrame" src="./de_bai.html" title="Video bài giảng Motion Graphic có tiếng" scrolling="no" style="display: block; width: 100%; height: 680px; border: 0; overflow: hidden;" allow="autoplay; fullscreen" allowfullscreen></iframe>
    </div>
    <div class="video-util">
      <span class="caption" style="margin:0;text-align:left;">Chọn tab Đề bài hoặc Lời giải, sau đó bấm Phát Video và chọn giọng Cô giáo / Thầy giáo để nghe giảng.</span>
      <a id="openVideoTab" class="btn btn-primary" href="./de_bai.html" target="_blank" rel="noopener">⛶ Mở video ở tab mới</a>
    </div>"""

NEW_JS = """
// === VIDEO MOTION GRAPHIC TỰ ĐỘNG CO GIÃN KHÔNG THANH TRƯỢT ===
(function() {
  const videoFrame = document.getElementById('videoFrame');
  const openVideoTab = document.getElementById('openVideoTab');
  const videoTabs = document.querySelectorAll('.video-tab');
  if (!videoFrame || !videoTabs.length) return;
  let frameResizeObserver = null;

  function adjustVideoFrameHeight() {
    try {
      const doc = videoFrame.contentDocument;
      if (!doc || !doc.body) return;
      doc.documentElement.style.overflow = 'hidden';
      doc.body.style.overflow = 'hidden';
      const h = Math.max(doc.body.scrollHeight, doc.documentElement.scrollHeight);
      if (h > 100) videoFrame.style.height = h + 'px';
    } catch (e) {}
  }

  videoFrame.addEventListener('load', () => {
    adjustVideoFrameHeight();
    try {
      const doc = videoFrame.contentDocument;
      if (frameResizeObserver) frameResizeObserver.disconnect();
      if (window.ResizeObserver && doc && doc.body) {
        frameResizeObserver = new ResizeObserver(adjustVideoFrameHeight);
        frameResizeObserver.observe(doc.body);
      }
    } catch (e) {}
  });

  window.addEventListener('resize', adjustVideoFrameHeight);

  videoTabs.forEach(tab => {
    tab.addEventListener('click', () => {
      videoTabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      const src = tab.getAttribute('data-src');
      videoFrame.src = src;
      if (openVideoTab) openVideoTab.href = src;
    });
  });
})();
"""

def find_matching_close(html, tag_name, content_start):
    """Đếm độ sâu thẻ lồng nhau để tìm đúng thẻ đóng của khối card."""
    depth = 1
    token_re = re.compile(rf'<(/?){tag_name}\b[^>]*>', re.IGNORECASE)
    for m in token_re.finditer(html, content_start):
        if m.group(1) == '/':
            depth -= 1
        else:
            depth += 1
        if depth == 0:
            return m.start()
    return None

def replace_part2(html):
    # 1. Tìm tiêu đề Phần 2: <h2>2. ...</h2> hoặc <h3>2. ...</h3>
    m_h2 = re.search(r'<h[23][^>]*>\s*2\.', html, re.IGNORECASE)
    if not m_h2:
        return html, False

    # 2. Lùi lại tìm đúng thẻ card (<section ... class="...card..."> hoặc <div ... class="...card...">) bao ngoài
    card_open_re = re.compile(
        r'<(section|div)\b[^>]*class=["\'][^"\']*\bcard\b[^"\']*["\'][^>]*>',
        re.IGNORECASE
    )
    candidates = list(card_open_re.finditer(html, 0, m_h2.start()))
    if not candidates:
        return html, False

    m_card = candidates[-1]
    tag_name = m_card.group(1).lower()
    content_start = m_card.end()
    end_idx = find_matching_close(html, tag_name, content_start)
    if end_idx is None:
        return html, False

    old_inner = html[content_start:end_idx]
    has_section_header = 'class="section-header"' in old_inner or "class='section-header'" in old_inner

    if has_section_header:
        header_html = (
            '\n      <div class="section-header">\n'
            '        <h2>2. Video bài giảng Motion Graphic tương tác</h2>\n'
            '        <span class="section-sub">Xem minh họa đề bài và lời giải chi tiết có giọng đọc</span>\n'
            '      </div>\n'
        )
    else:
        header_html = '\n    <h2>2. Video bài giảng Motion Graphic tương tác</h2>\n'

    new_html = html[:content_start] + header_html + VIDEO_BODY + "\n  " + html[end_idx:]
    return new_html, True

def main():
    index_path = os.path.join(os.getcwd(), "index.html")
    if not os.path.isfile(index_path):
        print("[ERROR] Không tìm thấy file index.html trong thư mục hiện tại!")
        return

    with open(index_path, "r", encoding="utf-8") as f:
        content = f.read()

    if 'id="videoFrame"' in content:
        print("[SKIP] File index.html này đã có sẵn Phần 2 chuẩn mới.")
        return

    # Tạo bản sao lưu an toàn trước khi sửa
    backup_path = index_path + ".bak"
    if not os.path.exists(backup_path):
        shutil.copy2(index_path, backup_path)

    content, ok = replace_part2(content)
    if not ok:
        print("[WARN] Không tìm thấy khối card chứa <h2>2. ...</h2> trong index.html.")
        return

    # Chèn CSS trước </style>
    if ".video-tabs" not in content and "</style>" in content:
        content = content.replace("</style>", NEW_CSS + "</style>", 1)

    # Chèn JS trước </script> cuối cùng
    if "adjustVideoFrameHeight" not in content:
        last_script_close = content.rfind("</script>")
        if last_script_close != -1:
            content = content[:last_script_close] + NEW_JS + "\n" + content[last_script_close:]
        elif "</body>" in content:
            content = content.replace("</body>", f"<script>{NEW_JS}</script>\n</body>", 1)

    with open(index_path, "w", encoding="utf-8") as f:
        f.write(content)

    print("[OK] Đã cập nhật Phần 2 chuẩn mới (không thanh trượt, giữ nguyên bố cục)!")
    print("     (Bản gốc đã được sao lưu tại: index.html.bak)")

if __name__ == "__main__":
    main()