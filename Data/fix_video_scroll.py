import os
import re

NEW_JS = """
// === TỰ ĐỘNG CO GIÃN CHIỀU CAO IFRAME VIDEO (CHỐNG LẶP VÔ TẬN) ===
(function() {
  const videoFrame = document.getElementById('videoFrame');
  if (!videoFrame) return;

  function adjustVideoFrameHeight() {
    try {
      const doc = videoFrame.contentDocument;
      if (!doc || !doc.body) return;
      // Gỡ min-height: 100vh bên trong iframe để tránh vòng lặp tự giãn
      doc.documentElement.style.overflow = 'hidden';
      doc.documentElement.style.height = 'auto';
      doc.documentElement.style.minHeight = '0';
      doc.body.style.overflow = 'hidden';
      doc.body.style.height = 'auto';
      doc.body.style.minHeight = '0';

      // Đo đúng chiều cao thực của các phần tử con trong body
      let maxBottom = 0;
      const bodyTop = doc.body.getBoundingClientRect().top;
      for (const el of doc.body.children) {
        const style = doc.defaultView ? doc.defaultView.getComputedStyle(el) : null;
        if (style && style.display === 'none') continue;
        const rect = el.getBoundingClientRect();
        const mb = style ? (parseFloat(style.marginBottom) || 0) : 0;
        maxBottom = Math.max(maxBottom, rect.bottom - bodyTop + mb);
      }
      const pb = doc.defaultView ? (parseFloat(doc.defaultView.getComputedStyle(doc.body).paddingBottom) || 0) : 0;
      const targetH = Math.ceil(Math.max(maxBottom + pb, 480));
      const clampedH = Math.min(targetH, 1200);

      if (Math.abs((parseInt(videoFrame.style.height, 10) || 0) - clampedH) > 2) {
        videoFrame.style.height = clampedH + 'px';
      }
    } catch (e) {}
  }

  videoFrame.addEventListener('load', () => {
    adjustVideoFrameHeight();
    setTimeout(adjustVideoFrameHeight, 250);
    setTimeout(adjustVideoFrameHeight, 800);
  });

  window.addEventListener('resize', adjustVideoFrameHeight);
})();
"""

OLD_JS_PATTERN = re.compile(
    r'// === (?:TỰ ĐỘNG CO GIÃN|VIDEO MOTION GRAPHIC).*?\}\)\(\);',
    re.DOTALL
)

def main():
    path = os.path.join(os.getcwd(), "index.html")
    if not os.path.isfile(path):
        print("[ERROR] Không tìm thấy file index.html trong thư mục hiện tại!")
        return

    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    if OLD_JS_PATTERN.search(html):
        html = OLD_JS_PATTERN.sub(NEW_JS.strip(), html, count=1)
    else:
        last_script = html.rfind("</script>")
        if last_script != -1:
            html = html[:last_script] + NEW_JS + "\n" + html[last_script:]
        else:
            print("[WARN] Không tìm thấy thẻ </script> trong index.html.")
            return

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)

    print("[OK] Đã sửa xong lỗi tự chạy dài! Hãy F5 lại trình duyệt.")

if __name__ == "__main__":
    main()