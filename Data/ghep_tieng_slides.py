import json
import subprocess
from pathlib import Path

slide_json = Path("slides/OxyzDroneClimax.json")
data = json.loads(slide_json.read_text(encoding="utf-8"))

for idx, s in enumerate(data["slides"], start=1):
    mp4_in = Path(s["file"])
    audio_in = Path(f"tts_audio/scene_{idx:02d}.mp3")
    if not audio_in.exists():
        print(f"Bo qua slide {idx}: khong thay {audio_in}")
        continue

    mp4_out = mp4_in.with_name(mp4_in.stem + "_audio.mp4")
    cmd = [
        "ffmpeg", "-y",
        "-i", str(mp4_in),
        "-i", str(audio_in),
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        str(mp4_out),
    ]
    subprocess.run(cmd, check=True)
    mp4_out.replace(mp4_in)
    print(f"Da ghep am thanh thanh cong cho Slide {idx}: {mp4_in.name}")