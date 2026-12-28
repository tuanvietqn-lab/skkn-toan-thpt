import os
import re

NEW_FRAME_BLOCK = """<div class="video-frame-wrap" style="width: 100%; overflow: hidden; border-radius: 12px; border: 1px solid #334155; background: #0b1324;">
      <iframe id="videoFrame" src="./de_bai.html" title="Video bài giảng Motion Graphic có tiếng" scrolling="no" style="display: block; width: 100%; height: 680px; border: 0; overflow: hidden;" allow="autoplay; fullscreen" allowfullscreen></iframe>
    </div>"""

AUTO_RESIZE_JS = """
// === TỰ ĐỘNG CO GIÃN CHIỀU CAO IFRAME VIDEO (KHÔNG THANH KÉO) ===
(function() {
  const videoFrame = document.getElementById('videoFrame');
  if (!videoFrame) return;
  let frameResizeObserver = null;

  function adjustVideoFrameHeight() {
    try {
      const doc = videoFrame.contentDocument;
      if (!doc || !doc.body) return;
      doc.documentElement.style.overflow = 'hidden';
      doc.body.style.overflow = 'hidden';
      const h = Math.max(
        doc.body.scrollHeight,
        doc.documentElement.scrollHeight,
        doc.body.offsetHeight
      );
      if (h > 100) videoFrame.style.height = (h + 8) + 'px';
    } catch (e) {}
  }

  videoFrame.addEventListener('load', () => {
    adjustVideoFrameHeight();
    setTimeout(adjustVideoFrameHeight, 250);
    setTimeout(adjustVideoFrameHeight, 800);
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
})();
"""

# Bắt đúng thẻ <div> bao ngoài <iframe id="videoFrame"...> đang bị khóa padding-bottom: 56.25%
WRAP_PATTERN = re.compile(
    r'<div\b[^>]*>\s*<iframe\b[^>]*id=["\']videoFrame["\'][^>]*>.*?</iframe>\s*</div>',
    re.IGNORECASE | re.DOTALL
)

def main():
    path = os.path.join(os.getcwd(), "index.html")
    if not os.path.isfile(path):
        print("[ERROR] Không tìm thấy file index.html trong thư mục hiện tại!")
        return

    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    if not WRAP_PATTERN.search(html):
        print("[WARN] Không tìm thấy khung <iframe id=\"videoFrame\"> trong index.html.")
        return

    # 1. Thay khung khóa 16:9 bằng khung co giãn không thanh trượt
    html = WRAP_PATTERN.sub(NEW_FRAME_BLOCK, html, count=1)

    # 2. Chèn JS tự động đo chiều cao (kèm trễ 250ms & 800ms cho font/layout bên trong)
    if "adjustVideoFrameHeight" not in html:
        last_script = html.rfind("</script>")
        if last_script != -1:
            html = html[:last_script] + AUTO_RESIZE_JS + "\n" + html[last_script:]
        elif "</body>" in html:
            html = html.replace("</body>", f"<script>{AUTO_RESIZE_JS}</script>\n</body>", 1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

    print("[OK] Đã bỏ khóa 16:9 và bật tự động co giãn chiều cao không thanh kéo cho index.html!")

if __name__ == "__main__":
    main()