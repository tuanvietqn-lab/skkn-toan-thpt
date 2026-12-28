import os
import re

NEW_CSS = """
  .btn-primary{background:linear-gradient(135deg,#0284c7,#0d9488);color:#fff}
  .video-tabs{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:12px}
  .video-tab{background:#0b1220;color:#cbd5e1;border:1px solid #334155;border-radius:9px;padding:8px 14px;font-weight:600;font-size:.9rem;cursor:pointer}
  .video-tab.active{background:linear-gradient(135deg,#0284c7,#0d9488);color:#fff;border-color:transparent}
  .video-util{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-top:10px}
"""

NEW_VIDEO_BLOCK = """<div class="video-tabs">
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

# Cách 1: Bắt nguyên khối chứa <h2>2. ...</h2>
PART2_PATTERN = re.compile(
    r'(<(?:section|div)\s+[^>]*>\s*<h[23][^>]*>\s*2\.[^<]*</h[23]>).*?(</(?:section|div)>)',
    re.IGNORECASE | re.DOTALL
)

# Cách 2: Bắt thẳng thẻ <video ...>...</video> (kèm dòng chú thích ngay sau nếu có)
VIDEO_TAG_PATTERN = re.compile(
    r'<video\b[^>]*>.*?</video>(?:\s*<p\b[^>]*>.*?</p>)?',
    re.IGNORECASE | re.DOTALL
)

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

    replaced = False

    if PART2_PATTERN.search(content):
        content = PART2_PATTERN.sub(
            lambda m: re.sub(r'<h[23][^>]*>.*?</h[23]>', '<h2>2. Video bài giảng Motion Graphic tương tác</h2>', m.group(1), count=1, flags=re.IGNORECASE | re.DOTALL)
                      + "\n    " + NEW_VIDEO_BLOCK + "\n  " + m.group(2),
            content,
            count=1
        )
        replaced = True
    elif VIDEO_TAG_PATTERN.search(content):
        content = VIDEO_TAG_PATTERN.sub(NEW_VIDEO_BLOCK, content, count=1)
        replaced = True

    if not replaced:
        print("[WARN] Không tìm thấy cả khối Phần 2 lẫn thẻ <video> trong index.html.")
        return

    if ".video-tabs" not in content and "</style>" in content:
        content = content.replace("</style>", NEW_CSS + "</style>", 1)

    if "adjustVideoFrameHeight" not in content:
        last_script_close = content.rfind("</script>")
        if last_script_close != -1:
            content = content[:last_script_close] + NEW_JS + "\n" + content[last_script_close:]
        elif "</body>" in content:
            content = content.replace("</body>", f"<script>{NEW_JS}</script>\n</body>", 1)

    with open(index_path, "w", encoding="utf-8") as f:
        f.write(content)

    print("[OK] Đã cập nhật thành công Phần 2 (không thanh trượt) cho index.html!")

if __name__ == "__main__":
    main()