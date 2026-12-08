import contextlib
import json
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np
from manim import *

# Mỗi phân cảnh tách riêng:
# - text: giữ nguyên ký hiệu toán học chuẩn để hiển thị trên phụ đề video và subtitles.srt
# - tts_text: phiên âm tiếng Việt tự nhiên để gTTS đọc chuẩn xác
NARRATION_SEGMENTS = [
    {
        "id": 1,
        "text": "Chào mừng các em đến với bài toán tối ưu chi phí thiết kế bể chứa hình trụ có nắp.",
        "tts_text": "Chào mừng các em đến với bài toán tối ưu chi phí thiết kế bể chứa hình trụ có nắp.",
        "default_dur": 5.5,
    },
    {
        "id": 2,
        "text": "Bể hình trụ có thể tích V = 54π m³, bán kính đáy r và chiều cao h = 54 / r².",
        "tts_text": "Bể hình trụ có thể tích Vê bằng năm mươi tư pi mét khối, bán kính đáy rờ và chiều cao hát bằng năm mươi tư chia rờ bình.",
        "default_dur": 7.5,
    },
    {
        "id": 3,
        "text": "Diện tích toàn phần của bể là S(r) = 2πr² + 108π / r, phụ thuộc duy nhất vào bán kính r.",
        "tts_text": "Diện tích toàn phần của bể là Ét rờ bằng hai pi rờ bình cộng một trăm linh tám pi chia rờ, phụ thuộc duy nhất vào bán kính rờ.",
        "default_dur": 8.0,
    },
    {
        "id": 4,
        "text": "Khi thay đổi bán kính r, chiều cao h biến thiên nghịch biến và đồ thị S(r) đạt đáy tại một điểm duy nhất.",
        "tts_text": "Khi thay đổi bán kính rờ, chiều cao hát biến thiên nghịch biến và đồ thị Ét rờ đạt đáy tại một điểm duy nhất.",
        "default_dur": 7.5,
    },
    {
        "id": 5,
        "text": "Giải phương trình đạo hàm S'(r) = 4πr − 108π / r² = 0, ta tìm được r³ = 27 nên r = 3 m.",
        "tts_text": "Giải phương trình đạo hàm Ét phẩy rờ bằng bốn pi rờ trừ một trăm linh tám pi chia rờ bình bằng không, ta tìm được rờ lập bằng hai mươi bảy nên rờ bằng ba mét.",
        "default_dur": 8.5,
    },
    {
        "id": 6,
        "text": "Khi r = 3 m và h = 6 m, tổng diện tích thép nhỏ nhất bằng 54π m², xấp xỉ 169,65 m².",
        "tts_text": "Khi rờ bằng ba mét và hát bằng sáu mét, tổng diện tích thép nhỏ nhất bằng năm mươi tư pi mét vuông, xấp xỉ một trăm sáu mươi chín phẩy sáu lăm mét vuông.",
        "default_dur": 8.0,
    },
]

TIMING_FILE = Path(__file__).with_name("narration_timings.json")


def get_ffmpeg_bin():
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def load_segment_durations():
    if TIMING_FILE.exists():
        try:
            data = json.loads(TIMING_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list) and len(data) == len(NARRATION_SEGMENTS):
                return data
        except Exception:
            pass
    return [seg["default_dur"] for seg in NARRATION_SEGMENTS]


def make_fraction(num_mob, den_mob, color=WHITE, buff=0.06):
    width = max(num_mob.width, den_mob.width) + 0.14
    bar = Line(LEFT * width / 2, RIGHT * width / 2, color=color, stroke_width=2)
    num_mob.next_to(bar, UP, buff=buff)
    den_mob.next_to(bar, DOWN, buff=buff)
    return VGroup(num_mob, bar, den_mob)


def format_srt_time(seconds):
    ms = int(round(seconds * 1000))
    hrs, rem = divmod(ms, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, millis = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def write_srt_file(durations, srt_path):
    lines = []
    cursor = 0.0
    for idx, (seg, dur) in enumerate(zip(NARRATION_SEGMENTS, durations), start=1):
        lines.append(f"{idx}\n{format_srt_time(cursor)} --> {format_srt_time(cursor + dur)}\n{seg['text']}\n")
        cursor += dur
    Path(srt_path).write_text("\n".join(lines), encoding="utf-8")


class CylinderTankOptimization(Scene):
    """
    Video minh họa Toán 12 (GDPT 2018):
    Ứng dụng đạo hàm tối ưu diện tích vật liệu thiết kế bể chứa hình trụ có nắp (V = 54π m³).
    """

    def construct(self):
        self.camera.background_color = "#0F172A"
        Text.set_default(font="Segoe UI")

        durations = load_segment_durations()

        # ==================== KHUNG PHỤ ĐỀ PHÍA DƯỚI CÙNG ====================
        sub_bg = RoundedRectangle(
            corner_radius=0.12,
            width=13.4,
            height=0.84,
            fill_color="#020617",
            fill_opacity=0.84,
            stroke_color="#38BDF8",
            stroke_width=1.3,
        ).move_to(np.array([0.0, -3.34, 0.0]))
        sub_bg.set_z_index(90)

        current_sub = Text("", font_size=18, color=WHITE).move_to(sub_bg.get_center())
        current_sub.set_z_index(95)
        self.add(sub_bg, current_sub)

        def show_subtitle(text_str, run_time=0.25):
            nonlocal current_sub
            new_sub = Text(text_str, font_size=18, color="#F8FAFC")
            if new_sub.width > 12.9:
                new_sub.scale_to_fit_width(12.9)
            new_sub.move_to(sub_bg.get_center())
            new_sub.set_z_index(95)
            self.play(ReplacementTransform(current_sub, new_sub), run_time=run_time)
            current_sub = new_sub

        # ==================== TIÊU ĐỀ & KHUNG BỐ CỤC ====================
        title = Text(
            "TỐI ƯU THIẾT KẾ BỂ CHỨA HÌNH TRỤ",
            font_size=23,
            weight=BOLD,
            color="#38BDF8",
        )
        subtitle_hdr = Text(
            "Toán 12 (GDPT 2018) • Ứng dụng đạo hàm",
            font_size=15,
            color="#94A3B8",
        )
        header = VGroup(title, subtitle_hdr).arrange(RIGHT, buff=0.5).to_edge(UP, buff=0.18)
        if header.width > 13.4:
            header.scale_to_fit_width(13.4)

        top_line = Line(LEFT * 6.85, RIGHT * 6.85, color="#334155", stroke_width=1.5).move_to(UP * 3.22)
        mid_line = Line(UP * 3.15, DOWN * 2.72, color="#334155", stroke_width=1.5).move_to(LEFT * 0.12 + UP * 0.21)

        # PHÂN CẢNH 1
        d1 = durations[0]
        show_subtitle(NARRATION_SEGMENTS[0]["text"], run_time=0.25)
        self.play(FadeIn(header), Create(top_line), Create(mid_line), run_time=1.0)
        self.wait(max(0.2, d1 - 1.25))

        # ==================== BÊN TRÁI (TRÊN): HÌNH TRỤ 3D CHUẨN NÉT KHUẤT ====================
        r_tracker = ValueTracker(3.0)

        def s_over_pi(rv):
            return 2.0 * (rv**2) + 108.0 / rv

        def build_cylinder():
            rv = r_tracker.get_value()
            hv = 54.0 / (rv**2)
            # Quy đổi kích thước hiển thị vừa khung trên-trái (y từ 0.72 đến 2.95)
            rx = np.clip(rv * 0.36, 0.45, 1.95)
            ry = rx * 0.24
            h_vis = np.clip(hv * 0.22, 0.45, 1.85)

            base_center = np.array([-3.55, 1.82 - h_vis / 2.0, 0.0])
            top_center = base_center + np.array([0.0, h_vis, 0.0])

            # Thân tô bán trong suốt
            body_poly = Polygon(
                base_center + LEFT * rx,
                top_center + LEFT * rx,
                top_center + RIGHT * rx,
                base_center + RIGHT * rx,
                fill_color="#0EA5E9",
                fill_opacity=0.14,
                stroke_width=0,
            )

            # Nắp trên: NÉT LIỀN hoàn toàn (nhìn thấy)
            top_ellipse = Ellipse(
                width=2 * rx,
                height=2 * ry,
                fill_color="#38BDF8",
                fill_opacity=0.22,
                stroke_color="#38BDF8",
                stroke_width=2.6,
            ).move_to(top_center)

            # Đáy dưới: nửa trước NÉT LIỀN, nửa sau NÉT ĐỨT (che khuất)
            front_arc = ParametricFunction(
                lambda th: base_center + np.array([rx * np.cos(th), ry * np.sin(th), 0.0]),
                t_range=[np.pi, 2 * np.pi],
                color="#38BDF8",
                stroke_width=2.6,
            )
            back_arc = DashedVMobject(
                ParametricFunction(
                    lambda th: base_center + np.array([rx * np.cos(th), ry * np.sin(th), 0.0]),
                    t_range=[0.0, np.pi],
                    color="#38BDF8",
                    stroke_width=2.0,
                ),
                num_dashes=14,
            )

            # Hai đường sinh biên: NÉT LIỀN
            left_edge = Line(base_center + LEFT * rx, top_center + LEFT * rx, color="#38BDF8", stroke_width=2.6)
            right_edge = Line(base_center + RIGHT * rx, top_center + RIGHT * rx, color="#38BDF8", stroke_width=2.6)

            # Trục đường cao và bán kính bên trong: NÉT ĐỨT
            axis_line = DashedLine(base_center, top_center, color="#94A3B8", stroke_width=2.0)
            rad_line = DashedLine(base_center, base_center + RIGHT * rx, color="#F97316", stroke_width=2.2)

            dot_o = Dot(base_center, color="#E2E8F0", radius=0.05)
            dot_o2 = Dot(top_center, color="#E2E8F0", radius=0.05)

            # Nhãn tách khỏi nét vẽ
            lbl_r = Text(f"r = {rv:.2f}m", font_size=13, weight=BOLD, color="#F97316")
            lbl_r.next_to(base_center + RIGHT * (rx * 0.55) + DOWN * ry, DOWN, buff=0.07)

            lbl_h = Text(f"h = {hv:.2f}m", font_size=13, weight=BOLD, color="#FDE047")
            lbl_h.next_to(right_edge, RIGHT, buff=0.14)

            return VGroup(
                body_poly, back_arc, front_arc, left_edge, right_edge, top_ellipse,
                axis_line, rad_line, dot_o, dot_o2, lbl_r, lbl_h
            )

        cylinder_mob = always_redraw(build_cylinder)

        # Thanh thông số động
        readout_bg = RoundedRectangle(
            corner_radius=0.08,
            width=6.2,
            height=0.40,
            fill_color="#1E293B",
            fill_opacity=0.95,
            stroke_color="#334155",
            stroke_width=1,
        ).move_to(np.array([-3.55, 0.28, 0.0]))

        def build_readout():
            rv = r_tracker.get_value()
            hv = 54.0 / (rv**2)
            sp = s_over_pi(rv)
            grp = VGroup(
                Text("r =", font_size=14, color="#F97316"),
                Text(f"{rv:.2f}m", font_size=14, weight=BOLD, color="#F97316"),
                Text("| h =", font_size=14, color="#94A3B8"),
                Text(f"{hv:.2f}m", font_size=14, weight=BOLD, color="#FDE047"),
                Text("| S_tp =", font_size=14, color="#94A3B8"),
                Text(f"{sp:.1f}π m²", font_size=14, weight=BOLD, color="#10B981"),
            ).arrange(RIGHT, buff=0.08)
            grp.move_to(readout_bg.get_center())
            return grp

        readout_grp = always_redraw(build_readout)

        # Bước 1 bên phải
        s1_title = Text("Bước 1: Khử chiều cao h theo bán kính r", font_size=16, weight=BOLD, color="#38BDF8")
        s1_l1 = Text("Thể tích cố định: V = πr²h = 54π (m³)", font_size=14, color="#CBD5E1")
        s1_l2 = VGroup(
            Text("⇒ h =", font_size=15, color="#FDE047"),
            make_fraction(Text("54", font_size=13, color="#FDE047"), Text("r²", font_size=13, color="#FDE047"), color="#FDE047"),
            Text("(với r > 0)", font_size=14, color="#94A3B8"),
        ).arrange(RIGHT, buff=0.08)
        s1_grp = VGroup(s1_title, s1_l1, s1_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s1_grp.move_to(np.array([3.3, 2.55, 0.0])).align_to(np.array([0.15, 0, 0]), LEFT)

        # PHÂN CẢNH 2
        d2 = durations[1]
        show_subtitle(NARRATION_SEGMENTS[1]["text"], run_time=0.25)
        self.play(FadeIn(cylinder_mob, readout_bg, readout_grp), FadeIn(s1_grp, shift=RIGHT * 0.15), run_time=1.3)
        self.wait(max(0.2, d2 - 1.55))

        # ==================== BÊN TRÁI (DƯỚI): ĐỒ THỊ S(r)/π ====================
        s_axes = Axes(
            x_range=[1.2, 5.2, 1],
            y_range=[45, 105, 15],
            x_length=5.0,
            y_length=1.85,
            axis_config={"color": "#64748B", "stroke_width": 1.8, "include_tip": True, "include_numbers": False},
        ).move_to(np.array([-3.55, -1.35, 0.0]))

        s_ticks = VGroup(
            Text("1.5", font_size=11, color="#CBD5E1").next_to(s_axes.c2p(1.5, 45), DOWN, buff=0.07),
            Text("3", font_size=12, weight=BOLD, color="#10B981").next_to(s_axes.c2p(3.0, 45), DOWN, buff=0.07),
            Text("4.5", font_size=11, color="#CBD5E1").next_to(s_axes.c2p(4.5, 45), DOWN, buff=0.07),
            Text("54π", font_size=11, weight=BOLD, color="#10B981").next_to(s_axes.c2p(1.2, 54), LEFT, buff=0.08),
            Text("90π", font_size=11, color="#CBD5E1").next_to(s_axes.c2p(1.2, 90), LEFT, buff=0.08),
            Text("r (m)", font_size=12, color="#94A3B8").next_to(s_axes.x_axis.get_end(), RIGHT, buff=0.05),
            Text("S(r)", font_size=12, color="#94A3B8").next_to(s_axes.y_axis.get_end(), RIGHT, buff=0.06),
        )

        s_curve = s_axes.plot(s_over_pi, x_range=[1.35, 4.9], color="#38BDF8", stroke_width=3.2)
        s_dot = always_redraw(lambda: Dot(s_axes.c2p(r_tracker.get_value(), s_over_pi(r_tracker.get_value())), color="#FDE047", radius=0.08))

        # Bước 2 bên phải
        s2_title = Text("Bước 2: Hàm diện tích toàn phần S(r)", font_size=16, weight=BOLD, color="#38BDF8")
        s2_l1 = VGroup(
            Text("S(r) = 2πr² + 2πrh = 2πr² +", font_size=14, color=WHITE),
            make_fraction(Text("108π", font_size=13, color="#FDE047"), Text("r", font_size=13, color="#FDE047"), color="#FDE047"),
        ).arrange(RIGHT, buff=0.07)
        s2_grp = VGroup(s2_title, s2_l1).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s2_grp.next_to(s1_grp, DOWN, aligned_edge=LEFT, buff=0.22)

        # PHÂN CẢNH 3
        d3 = durations[2]
        show_subtitle(NARRATION_SEGMENTS[2]["text"], run_time=0.25)
        self.play(Create(s_axes), FadeIn(s_ticks), Create(s_curve), FadeIn(s_dot), FadeIn(s2_grp, shift=RIGHT * 0.15), run_time=1.5)
        self.wait(max(0.2, d3 - 1.75))

        # PHÂN CẢNH 4: Biến đổi hình trụ theo r từ 1.6 -> 4.6 để thấy rõ S(r) thay đổi
        d4 = durations[3]
        show_subtitle(NARRATION_SEGMENTS[3]["text"], run_time=0.25)
        self.play(r_tracker.animate.set_value(1.65), run_time=1.4)
        self.play(r_tracker.animate.set_value(4.55), run_time=2.0)
        self.wait(max(0.2, d4 - 3.65))

        # ==================== BƯỚC 3: ĐẠO HÀM S'(r) = 0 ====================
        s3_title = Text("Bước 3: Đạo hàm & Tìm cực tiểu", font_size=16, weight=BOLD, color="#38BDF8")
        s3_l1 = VGroup(
            Text("S'(r) = 4πr −", font_size=14, color="#CBD5E1"),
            make_fraction(Text("108π", font_size=13, color="#CBD5E1"), Text("r²", font_size=13, color="#CBD5E1"), color="#CBD5E1"),
            Text("= 0  ⇔  r³ = 27", font_size=14, color="#CBD5E1"),
        ).arrange(RIGHT, buff=0.07)
        s3_l2 = Text("⇔ r = 3 m   ⇒   h = 54 / 3² = 6 m  (h = 2r)", font_size=15, weight=BOLD, color="#10B981")
        s3_grp = VGroup(s3_title, s3_l1, s3_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s3_grp.next_to(s2_grp, DOWN, aligned_edge=LEFT, buff=0.22)

        min_pt = s_axes.c2p(3.0, 54.0)
        min_dot = Dot(min_pt, color="#10B981", radius=0.09)
        min_vline = DashedLine(s_axes.c2p(3.0, 45.0), min_pt, color="#10B981", stroke_width=1.6)
        min_badge = Text("Min (3 ; 54π)", font_size=13, weight=BOLD, color="#10B981").next_to(min_dot, UP, buff=0.10)

        # PHÂN CẢNH 5
        d5 = durations[4]
        show_subtitle(NARRATION_SEGMENTS[4]["text"], run_time=0.25)
        self.play(FadeIn(s3_grp, shift=RIGHT * 0.15), run_time=1.3)
        self.play(r_tracker.animate.set_value(3.0), run_time=1.8)
        self.play(FadeIn(min_dot, min_badge), Create(min_vline), run_time=0.7)
        self.wait(max(0.2, d5 - 4.05))

        # ==================== BƯỚC 4: KẾT LUẬN ĐÓNG KHUNG ====================
        res_box = RoundedRectangle(
            corner_radius=0.1,
            width=6.4,
            height=0.82,
            fill_color="#065F46",
            fill_opacity=0.45,
            stroke_color="#10B981",
            stroke_width=2,
        )
        res_txt = Text(
            "S_min = 54π m² ≈ 169.65 m²  tại r = 3 m, h = 6 m",
            font_size=15,
            weight=BOLD,
            color="#6EE7B7",
        ).move_to(res_box.get_center())
        res_grp = VGroup(res_box, res_txt).next_to(s3_grp, DOWN, aligned_edge=LEFT, buff=0.22)

        # PHÂN CẢNH 6
        d6 = durations[5]
        show_subtitle(NARRATION_SEGMENTS[5]["text"], run_time=0.25)
        self.play(FadeIn(res_grp), Indicate(min_dot, color="#FDE047"), run_time=1.2)
        self.wait(max(0.5, d6 - 1.45))


def synthesize_all_tts_gtts(audio_dir: Path, ffmpeg_bin: str):
    from gtts import gTTS

    audio_dir.mkdir(parents=True, exist_ok=True)
    durations = []
    wav_paths = []
    for seg in NARRATION_SEGMENTS:
        out_mp3 = audio_dir / f"seg_{seg['id']:02d}.mp3"
        out_wav = audio_dir / f"seg_{seg['id']:02d}.wav"

        for attempt in range(3):
            if out_mp3.exists() and out_mp3.stat().st_size > 1024:
                break
            if out_mp3.exists():
                out_mp3.unlink()
            try:
                tts = gTTS(text=seg["tts_text"], lang="vi", slow=False)
                tts.save(str(out_mp3))
            except Exception:
                pass
            if out_mp3.exists() and out_mp3.stat().st_size > 1024:
                break
            time.sleep(1.5)

        if not out_mp3.exists() or out_mp3.stat().st_size <= 1024:
            raise RuntimeError(f"Không thể tạo giọng đọc gTTS cho phân cảnh {seg['id']} sau 3 lần thử.")

        subprocess.run(
            [ffmpeg_bin, "-y", "-i", str(out_mp3), "-ar", "44100", "-ac", "1", str(out_wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        with contextlib.closing(wave.open(str(out_wav), "r")) as wf:
            raw_dur = wf.getnframes() / float(wf.getframerate())

        dur = raw_dur + 0.35
        durations.append(round(dur, 3))
        wav_paths.append(out_wav)
    return durations, wav_paths


def build_complete_video(quality_flag: str = "-qh"):
    base_dir = Path(__file__).resolve().parent
    audio_dir = base_dir / "tts_audio"
    ffmpeg_bin = get_ffmpeg_bin()

    print("1/4 Đang tạo giọng đọc tiếng Việt bằng gTTS...")
    durations, wav_paths = synthesize_all_tts_gtts(audio_dir, ffmpeg_bin)
    TIMING_FILE.write_text(json.dumps(durations, ensure_ascii=False, indent=2), encoding="utf-8")
    write_srt_file(durations, base_dir / "subtitles.srt")

    print(f"2/4 Đang render video Manim Full HD ({quality_flag})...")
    subprocess.run(
        [sys.executable, "-m", "manim", quality_flag, str(base_dir / "manim_simulation.py"), "CylinderTankOptimization"],
        check=True,
        cwd=str(base_dir),
    )

    print("3/4 Đang ghép âm thanh theo đúng nhịp từng phân cảnh...")
    concat_wav = audio_dir / "full_narration.wav"
    filter_parts, inputs = [], []
    for idx, (wav, dur) in enumerate(zip(wav_paths, durations)):
        inputs.extend(["-i", str(wav)])
        filter_parts.append(f"[{idx}:a]apad=whole_dur={dur:.3f}[a{idx}]")
    concat_labels = "".join(f"[a{i}]" for i in range(len(wav_paths)))
    filter_complex = ";".join(filter_parts) + f";{concat_labels}concat=n={len(wav_paths)}:v=0:a=1[aout]"

    subprocess.run(
        [ffmpeg_bin, "-y", *inputs, "-filter_complex", filter_complex, "-map", "[aout]", str(concat_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    mp4_candidates = sorted(
        (base_dir / "media" / "videos").rglob("CylinderTankOptimization.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not mp4_candidates:
        raise FileNotFoundError("Không tìm thấy CylinderTankOptimization.mp4 sau khi render Manim.")

    final_mp4 = base_dir / "video_hoan_chinh.mp4"
    print("4/4 Đang xuất tệp video_hoan_chinh.mp4...")
    subprocess.run(
        [
            ffmpeg_bin, "-y", "-i", str(mp4_candidates[0]), "-i", str(concat_wav),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"HOÀN TẤT! File video có tiếng đã lưu tại: {final_mp4}")


if __name__ == "__main__":
    write_srt_file(load_segment_durations(), Path(__file__).with_name("subtitles.srt"))
    if "--build-video" in sys.argv:
        build_complete_video("-qh")
