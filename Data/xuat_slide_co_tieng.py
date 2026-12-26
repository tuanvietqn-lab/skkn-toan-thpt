import json
import subprocess
from pathlib import Path

# ==============================================================================
# CAU HINH DUONG DAN
# ==============================================================================
SLIDE_JSON = Path("slides/OxyzDroneClimax.json")
AUDIO_DIR = Path("tts_audio")
OUT_DIR = Path("web_slides")
OUT_DIR.mkdir(exist_ok=True)


def build_slides():
    if not SLIDE_JSON.exists():
        raise FileNotFoundError(f"Khong tim thay {SLIDE_JSON}. Hay chay render Manim truoc!")

    data = json.loads(SLIDE_JSON.read_text(encoding="utf-8"))
    slides = data.get("slides", [])
    if not slides:
        raise ValueError("File JSON khong co slide nao!")

    video_list = []

    for idx, s in enumerate(slides, start=1):
        mp4_in = Path(s["file"])
        audio_in = AUDIO_DIR / f"scene_{idx:02d}.mp3"
        mp4_out = OUT_DIR / f"slide_{idx:02d}.mp4"

        if not mp4_in.exists():
            print(f"[CANH BAO] Khong thay video: {mp4_in}")
            continue

        if audio_in.exists():
            # Ep ghep luong hinh (0:v:0) + luong tieng MP3 (1:a:0)
            cmd = [
                "ffmpeg", "-y",
                "-i", str(mp4_in),
                "-i", str(audio_in),
                "-map", "0:v:0",
                "-map", "1:a:0",
                "-c:v", "copy",
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest",
                str(mp4_out),
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"[OK] Da ghep tieng -> {mp4_out}")
        else:
            # Neu slide khong co file mp3 thi copy nguyen video
            cmd = ["ffmpeg", "-y", "-i", str(mp4_in), "-c", "copy", str(mp4_out)]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"[OK] Khong co MP3, copy video -> {mp4_out}")

        video_list.append(mp4_out.name)

    # Tao file HTML trinh chieu tuong tac co tieng 100%
    html_content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Trình chiếu Oxyz - Drone &amp; Trạm phát sóng</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: #0b1324;
      color: #f8fafc;
      font-family: "Segoe UI", Arial, sans-serif;
      overflow: hidden;
      height: 100vh;
      width: 100vw;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    video {{
      width: 100vw;
      height: 100vh;
      object-fit: contain;
      background: #0b1324;
    }}
    #start-overlay {{
      position: fixed;
      inset: 0;
      background: rgba(11, 19, 36, 0.92);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 18px;
      z-index: 50;
    }}
    #start-overlay h1 {{
      font-size: 28px;
      color: #f59e0b;
      text-align: center;
      padding: 0 20px;
    }}
    #start-btn {{
      padding: 16px 34px;
      font-size: 20px;
      font-weight: 700;
      color: #0b1324;
      background: #f59e0b;
      border: none;
      border-radius: 12px;
      cursor: pointer;
      box-shadow: 0 8px 24px rgba(245, 158, 11, 0.35);
      transition: transform 0.15s ease;
    }}
    #start-btn:hover {{ transform: scale(1.04); }}
    .controls {{
      position: fixed;
      right: 20px;
      bottom: 18px;
      display: flex;
      align-items: center;
      gap: 8px;
      background: rgba(15, 23, 42, 0.82);
      padding: 8px 12px;
      border-radius: 12px;
      border: 1px solid rgba(148, 163, 184, 0.3);
      z-index: 20;
      opacity: 0.75;
      transition: opacity 0.2s;
    }}
    .controls:hover {{ opacity: 1; }}
    .controls button {{
      background: #1e293b;
      color: #f8fafc;
      border: 1px solid rgba(148, 163, 184, 0.35);
      border-radius: 8px;
      padding: 7px 12px;
      font-size: 16px;
      cursor: pointer;
    }}
    .controls button:hover {{ background: #334155; }}
    #counter {{
      font-size: 15px;
      font-weight: 600;
      min-width: 54px;
      text-align: center;
      color: #f59e0b;
    }}
  </style>
</head>
<body>
  <div id="start-overlay">
    <h1>BÀI TOÁN THỰC TẾ OXYZ: DRONE &amp; TRẠM PHÁT SÓNG</h1>
    <button id="start-btn">▶ BẮT ĐẦU TRÌNH CHIẾU (CÓ TIẾNG)</button>
  </div>

  <video id="player" playsinline preload="auto"></video>

  <div class="controls">
    <button id="prev-btn" title="Slide trước (←)">◀</button>
    <span id="counter">1 / {len(video_list)}</span>
    <button id="next-btn" title="Slide tiếp (→ / Space)">▶</button>
    <button id="replay-btn" title="Phát lại (R)">↻</button>
    <button id="mute-btn" title="Bật/Tắt tiếng (M)">🔊</button>
    <button id="fs-btn" title="Toàn màn hình (F)">⛶</button>
  </div>

  <script>
    const slides = {json.dumps(video_list)};
    let current = 0;

    const player = document.getElementById("player");
    const overlay = document.getElementById("start-overlay");
    const counter = document.getElementById("counter");
    const muteBtn = document.getElementById("mute-btn");

    function loadSlide(index, autoPlay = true) {{
      if (index < 0) index = 0;
      if (index >= slides.length) index = slides.length - 1;
      current = index;
      player.src = slides[current];
      player.currentTime = 0;
      counter.textContent = `${{current + 1}} / ${{slides.length}}`;
      if (autoPlay) {{
        player.play().catch(err => console.log("Play error:", err));
      }}
    }}

    document.getElementById("start-btn").addEventListener("click", () => {{
      overlay.style.display = "none";
      player.muted = false;
      player.volume = 1.0;
      loadSlide(0, true);
    }});

    document.getElementById("prev-btn").addEventListener("click", () => loadSlide(current - 1));
    document.getElementById("next-btn").addEventListener("click", () => loadSlide(current + 1));
    document.getElementById("replay-btn").addEventListener("click", () => {{
      player.currentTime = 0;
      player.play();
    }});
    muteBtn.addEventListener("click", () => {{
      player.muted = !player.muted;
      muteBtn.textContent = player.muted ? "🔇" : "🔊";
    }});
    document.getElementById("fs-btn").addEventListener("click", () => {{
      if (!document.fullscreenElement) {{
        document.documentElement.requestFullscreen();
      }} else {{
        document.exitFullscreen();
      }}
    }});

    document.addEventListener("keydown", (e) => {{
      if (overlay.style.display !== "none") return;
      if (e.key === "ArrowRight" || e.key === " " || e.key === "Enter") {{
        e.preventDefault();
        loadSlide(current + 1);
      }} else if (e.key === "ArrowLeft") {{
        e.preventDefault();
        loadSlide(current - 1);
      }} else if (e.key.toLowerCase() === "r") {{
        player.currentTime = 0;
        player.play();
      }} else if (e.key.toLowerCase() === "m") {{
        player.muted = !player.muted;
        muteBtn.textContent = player.muted ? "🔇" : "🔊";
      }} else if (e.key.toLowerCase() === "f") {{
        document.getElementById("fs-btn").click();
      }}
    }});
  </script>
</body>
</html>
"""
    html_path = OUT_DIR / "index.html"
    html_path.write_text(html_content, encoding="utf-8")
    print(f"\nHOAN TAT! Hay mo file: {html_path.resolve()}")


if __name__ == "__main__":
    build_slides()