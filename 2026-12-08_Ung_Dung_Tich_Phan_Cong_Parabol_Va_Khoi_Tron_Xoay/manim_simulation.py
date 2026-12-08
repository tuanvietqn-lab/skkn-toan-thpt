import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from manim import *

# Danh sách phân cảnh lời giảng tiếng Việt (dùng cho edge-tts, phụ đề trên video và subtitles.srt)
NARRATION_SEGMENTS = [
    {
        "id": 1,
        "text": "Chào mừng các em đến với bài toán ứng dụng tích phân thiết kế cổng chào Parabol.",
        "default_dur": 5.0,
    },
    {
        "id": 2,
        "text": "Gắn hệ trục tọa độ Oxy với gốc O tại trung điểm chân cổng, parabol có phương trình y bằng 4 trừ một phần tư x bình.",
        "default_dur": 7.5,
    },
    {
        "id": 3,
        "text": "Tổng diện tích mặt thoáng cổng vòm được tính bằng tích phân từ âm 4 đến 4, cho kết quả 64 phần 3 mét vuông.",
        "default_dur": 7.2,
    },
    {
        "id": 4,
        "text": "Đặt nửa bề rộng cửa kính là t, khi t thay đổi từ 0 đến 4 thì diện tích cửa kính biến thiên như đồ thị bên dưới.",
        "default_dur": 7.4,
    },
    {
        "id": 5,
        "text": "Lấy đạo hàm S phẩy theo t bằng 8 trừ ba phần hai t bình bằng 0, ta tìm được t tối ưu xấp xỉ 2 phẩy 31 mét.",
        "default_dur": 7.5,
    },
    {
        "id": 6,
        "text": "Khi đó diện tích cửa kính đạt cực đại khoảng 12 phẩy 32 mét vuông, giúp phần đá ốp trang trí nhỏ nhất còn khoảng 9 phẩy 02 mét vuông.",
        "default_dur": 8.4,
    },
]

TIMING_FILE = Path(__file__).with_name("narration_timings.json")


def load_segment_durations():
    """Đọc thời lượng thực tế của các file MP3 (nếu đã tạo bằng edge-tts), ngược lại dùng default_dur."""
    if TIMING_FILE.exists():
        try:
            data = json.loads(TIMING_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list) and len(data) == len(NARRATION_SEGMENTS):
                return data
        except Exception:
            pass
    return [seg["default_dur"] for seg in NARRATION_SEGMENTS]


def make_fraction(num_mob, den_mob, color=WHITE, buff=0.06):
    """Tạo phân số xếp chồng trực quan không phụ thuộc LaTeX ngoài."""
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
    """Xuất file phụ đề chuẩn .srt đồng bộ theo thời lượng từng phân cảnh."""
    lines = []
    cursor = 0.0
    for idx, (seg, dur) in enumerate(zip(NARRATION_SEGMENTS, durations), start=1):
        start_str = format_srt_time(cursor)
        end_str = format_srt_time(cursor + dur)
        lines.append(f"{idx}\n{start_str} --> {end_str}\n{seg['text']}\n")
        cursor += dur
    Path(srt_path).write_text("\n".join(lines), encoding="utf-8")


class ParabolArchOptimization(Scene):
    """
    Video minh họa Toán 12 (GDPT 2018):
    Ứng dụng tích phân tính diện tích cổng Parabol & tối ưu kích thước cửa kính MNPQ.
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

        # ==================== TIÊU ĐỀ & ĐƯỜNG CHIA BỐ CỤC ====================
        title = Text(
            "ỨNG DỤNG TÍCH PHÂN: CỔNG CHÀO PARABOL",
            font_size=23,
            weight=BOLD,
            color="#38BDF8",
        )
        subtitle_hdr = Text(
            "Toán 12 (GDPT 2018) • Diện tích & Tối ưu",
            font_size=15,
            color="#94A3B8",
        )
        header = VGroup(title, subtitle_hdr).arrange(RIGHT, buff=0.5).to_edge(UP, buff=0.18)
        if header.width > 13.4:
            header.scale_to_fit_width(13.4)

        top_line = Line(LEFT * 6.85, RIGHT * 6.85, color="#334155", stroke_width=1.5).move_to(UP * 3.22)
        mid_line = Line(UP * 3.15, DOWN * 2.72, color="#334155", stroke_width=1.5).move_to(LEFT * 0.12 + UP * 0.21)

        # PHÂN CẢNH 1: Giới thiệu
        d1 = durations[0]
        show_subtitle(NARRATION_SEGMENTS[0]["text"], run_time=0.25)
        self.play(FadeIn(header), Create(top_line), Create(mid_line), run_time=1.0)
        self.wait(max(0.2, d1 - 1.25))

        # ==================== BÊN TRÁI (TRÊN): MÔ HÌNH PARABOL & CỬA KÍNH ====================
        def parabol_fn(x):
            return 4.0 - 0.25 * (x**2)

        def glass_area_fn(t):
            return 2.0 * t * parabol_fn(t)

        arch_axes = Axes(
            x_range=[-4.8, 4.8, 2],
            y_range=[0, 4.7, 1],
            x_length=5.2,
            y_length=2.1,
            axis_config={"color": "#64748B", "stroke_width": 1.8, "include_tip": True, "include_numbers": False},
        ).move_to(np.array([-3.55, 1.92, 0.0]))

        arch_ticks = VGroup()
        for xv in [-4, 0, 4]:
            lbl = Text(str(xv), font_size=12, color="#CBD5E1").next_to(arch_axes.c2p(xv, 0), DOWN, buff=0.07)
            arch_ticks.add(lbl)
        lbl_h = Text("4", font_size=12, color="#CBD5E1").next_to(arch_axes.c2p(0, 4), LEFT, buff=0.16)
        arch_ticks.add(lbl_h)

        parabola_curve = arch_axes.plot(parabol_fn, x_range=[-4, 4], color="#F97316", stroke_width=3.5)
        stone_area = arch_axes.get_area(parabola_curve, x_range=[-4, 4], color="#F97316", opacity=0.22)

        t_tracker = ValueTracker(1.4)

        def build_glass_rect():
            tv = t_tracker.get_value()
            yv = parabol_fn(tv)
            p_bl = arch_axes.c2p(-tv, 0)
            p_tr = arch_axes.c2p(tv, yv)
            w = max(0.02, p_tr[0] - p_bl[0])
            h_rect = max(0.02, p_tr[1] - p_bl[1])
            rect = Rectangle(
                width=w,
                height=h_rect,
                fill_color="#38BDF8",
                fill_opacity=0.35,
                stroke_color="#38BDF8",
                stroke_width=2.5,
            )
            rect.move_to((p_bl + p_tr) / 2.0)
            return rect

        glass_rect = always_redraw(build_glass_rect)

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
            tv = t_tracker.get_value()
            sg = glass_area_fn(tv)
            ss = (64.0 / 3.0) - sg
            grp = VGroup(
                Text("t =", font_size=14, color="#38BDF8"),
                Text(f"{tv:.2f}m", font_size=14, weight=BOLD, color="#38BDF8"),
                Text("| S_kính =", font_size=14, color="#94A3B8"),
                Text(f"{sg:.2f}m²", font_size=14, weight=BOLD, color="#FDE047"),
                Text("| S_đá =", font_size=14, color="#94A3B8"),
                Text(f"{ss:.2f}m²", font_size=14, weight=BOLD, color="#F97316"),
            ).arrange(RIGHT, buff=0.08)
            grp.move_to(readout_bg.get_center())
            return grp

        readout_grp = always_redraw(build_readout)

        # Bước 1 bên phải
        s1_title = Text("Bước 1: Phương trình Parabol (P)", font_size=16, weight=BOLD, color="#38BDF8")
        s1_l1 = Text("Đỉnh I(0; 4), qua A(-4; 0), B(4; 0)", font_size=15, color="#CBD5E1")
        s1_l2 = VGroup(
            Text("⇒ y = 4 −", font_size=16, color="#FDE047"),
            make_fraction(Text("1", font_size=14, color="#FDE047"), Text("4", font_size=14, color="#FDE047"), color="#FDE047"),
            Text("x²", font_size=16, color="#FDE047"),
        ).arrange(RIGHT, buff=0.08)
        s1_grp = VGroup(s1_title, s1_l1, s1_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        s1_grp.move_to(np.array([3.3, 2.55, 0.0])).align_to(np.array([0.15, 0, 0]), LEFT)

        # PHÂN CẢNH 2: Dựng hệ trục, Parabol và Bước 1
        d2 = durations[1]
        show_subtitle(NARRATION_SEGMENTS[1]["text"], run_time=0.25)
        self.play(Create(arch_axes), FadeIn(arch_ticks), run_time=1.0)
        self.play(Create(parabola_curve), FadeIn(s1_grp, shift=RIGHT * 0.15), run_time=1.4)
        self.wait(max(0.2, d2 - 2.65))

        # PHÂN CẢNH 3: Tô diện tích cổng + Bước 2
        s2_title = Text("Bước 2: Tổng diện tích cổng Parabol", font_size=16, weight=BOLD, color="#38BDF8")
        s2_eq = VGroup(
            Text("S_cổng = ∫₋₄⁴ (4 − ¼x²) dx =", font_size=15, color=WHITE),
            make_fraction(Text("64", font_size=14, color="#10B981"), Text("3", font_size=14, color="#10B981"), color="#10B981"),
            Text("m² ≈ 21.33 m²", font_size=15, weight=BOLD, color="#10B981"),
        ).arrange(RIGHT, buff=0.08)
        s2_grp = VGroup(s2_title, s2_eq).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        s2_grp.next_to(s1_grp, DOWN, aligned_edge=LEFT, buff=0.24)

        d3 = durations[2]
        show_subtitle(NARRATION_SEGMENTS[2]["text"], run_time=0.25)
        self.play(FadeIn(stone_area), FadeIn(s2_grp, shift=RIGHT * 0.15), run_time=1.3)
        self.wait(max(0.2, d3 - 1.55))

        # ==================== BÊN TRÁI (DƯỚI): ĐỒ THỊ S_kính(t) ====================
        area_axes = Axes(
            x_range=[0, 4.3, 1],
            y_range=[0, 14.5, 4],
            x_length=5.1,
            y_length=1.85,
            axis_config={"color": "#64748B", "stroke_width": 1.8, "include_tip": True, "include_numbers": False},
        ).move_to(np.array([-3.55, -1.35, 0.0]))

        area_ticks = VGroup(
            Text("0", font_size=12, color="#CBD5E1").next_to(area_axes.c2p(0, 0), DOWN, buff=0.07),
            Text("2.31", font_size=12, color="#10B981").next_to(area_axes.c2p(2.31, 0), DOWN, buff=0.07),
            Text("4", font_size=12, color="#CBD5E1").next_to(area_axes.c2p(4, 0), DOWN, buff=0.07),
            Text("t", font_size=13, color="#94A3B8").next_to(area_axes.x_axis.get_end(), RIGHT, buff=0.06),
            Text("S_kính(t)", font_size=12, color="#94A3B8").next_to(area_axes.y_axis.get_end(), RIGHT, buff=0.08),
        )

        area_curve = area_axes.plot(glass_area_fn, x_range=[0, 4], color="#38BDF8", stroke_width=3.2)
        area_dot = always_redraw(
            lambda: Dot(
                area_axes.c2p(t_tracker.get_value(), glass_area_fn(t_tracker.get_value())),
                color="#FDE047",
                radius=0.075,
            )
        )

        # PHÂN CẢNH 4: Xuất hiện cửa kính + đồ thị S(t) + trượt t
        d4 = durations[3]
        show_subtitle(NARRATION_SEGMENTS[3]["text"], run_time=0.25)
        self.play(
            FadeIn(glass_rect, readout_bg, readout_grp),
            Create(area_axes),
            FadeIn(area_ticks),
            Create(area_curve),
            FadeIn(area_dot),
            run_time=1.4,
        )
        self.play(t_tracker.animate.set_value(0.6), run_time=1.1)
        self.play(t_tracker.animate.set_value(3.5), run_time=1.8)
        self.wait(max(0.2, d4 - 4.55))

        # ==================== BƯỚC 3 BÊN PHẢI: ĐẠO HÀM & TÌM CỰC ĐẠI ====================
        s3_title = Text("Bước 3: Tối ưu diện tích cửa kính", font_size=16, weight=BOLD, color="#38BDF8")
        s3_l1 = Text("S(t) = 2t(4 − ¼t²) = 8t − ½t³,   t ∈ (0; 4)", font_size=15, color=WHITE)
        s3_l2 = VGroup(
            Text("S'(t) = 8 −", font_size=15, color="#CBD5E1"),
            make_fraction(Text("3", font_size=13, color="#CBD5E1"), Text("2", font_size=13, color="#CBD5E1"), color="#CBD5E1"),
            Text("t² = 0  ⇔  t =", font_size=15, color="#CBD5E1"),
            make_fraction(Text("4√3", font_size=13, color="#10B981"), Text("3", font_size=13, color="#10B981"), color="#10B981"),
            Text("≈ 2.31 m", font_size=15, weight=BOLD, color="#10B981"),
        ).arrange(RIGHT, buff=0.08)
        s3_grp = VGroup(s3_title, s3_l1, s3_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        s3_grp.next_to(s2_grp, DOWN, aligned_edge=LEFT, buff=0.24)

        t_opt = 4.0 / np.sqrt(3.0)
        s_opt = glass_area_fn(t_opt)
        max_pt = area_axes.c2p(t_opt, s_opt)
        max_dot = Dot(max_pt, color="#10B981", radius=0.09)
        max_vline = DashedLine(area_axes.c2p(t_opt, 0), max_pt, color="#10B981", stroke_width=1.6)
        max_badge = Text("Max ≈ 12.32", font_size=13, weight=BOLD, color="#10B981").next_to(max_dot, UP, buff=0.08)

        # PHÂN CẢNH 5: Tính S'(t) = 0 và đưa t về t_opt
        d5 = durations[4]
        show_subtitle(NARRATION_SEGMENTS[4]["text"], run_time=0.25)
        self.play(FadeIn(s3_grp, shift=RIGHT * 0.15), run_time=1.2)
        self.play(t_tracker.animate.set_value(t_opt), run_time=1.8)
        self.play(FadeIn(max_dot, max_badge), Create(max_vline), run_time=0.7)
        self.wait(max(0.2, d5 - 3.95))

        # ==================== BƯỚC 4: KẾT LUẬN ĐÓNG KHUNG ====================
        s4_box = RoundedRectangle(
            corner_radius=0.1,
            width=6.4,
            height=1.05,
            fill_color="#065F46",
            fill_opacity=0.45,
            stroke_color="#10B981",
            stroke_width=2,
        )
        s4_l1 = Text("S_kính max = 64√3/9 ≈ 12.32 m²  (chiều cao 8/3 m)", font_size=15, weight=BOLD, color="#6EE7B7")
        s4_l2 = Text("S_đá min = 64/3 − 64√3/9 ≈ 9.02 m²", font_size=15, weight=BOLD, color="#FDE68A")
        s4_txt = VGroup(s4_l1, s4_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to(s4_box.get_center())
        s4_grp = VGroup(s4_box, s4_txt).next_to(s3_grp, DOWN, aligned_edge=LEFT, buff=0.25)

        # PHÂN CẢNH 6: Kết luận cuối cùng
        d6 = durations[5]
        show_subtitle(NARRATION_SEGMENTS[5]["text"], run_time=0.25)
        self.play(FadeIn(s4_grp), Indicate(max_dot, color="#FDE047"), run_time=1.2)
        self.wait(max(0.5, d6 - 1.45))


# ==================== PIPELINE TỰ ĐỘNG EDGE-TTS + MANIM + FFMPEG ====================
async def synthesize_all_tts(audio_dir: Path, voice: str = "vi-VN-HoaiMyNeural"):
    import edge_tts
    from mutagen.mp3 import MP3

    audio_dir.mkdir(parents=True, exist_ok=True)
    durations = []
    mp3_paths = []
    for seg in NARRATION_SEGMENTS:
        out_mp3 = audio_dir / f"seg_{seg['id']:02d}.mp3"
        communicate = edge_tts.Communicate(seg["text"], voice)
        await communicate.save(str(out_mp3))
        dur = float(MP3(str(out_mp3)).info.length) + 0.35
        durations.append(round(dur, 3))
        mp3_paths.append(out_mp3)
    return durations, mp3_paths


def build_complete_video(quality_flag: str = "-pqh"):
    base_dir = Path(__file__).resolve().parent
    audio_dir = base_dir / "tts_audio"

    print("1/4: Đang tạo giọng đọc tiếng Việt bằng edge-tts...")
    durations, mp3_paths = asyncio.run(synthesize_all_tts(audio_dir))
    TIMING_FILE.write_text(json.dumps(durations, ensure_ascii=False, indent=2), encoding="utf-8")

    print("2/4: Đang xuất file phụ đề subtitles.srt...")
    write_srt_file(durations, base_dir / "subtitles.srt")

    print("3/4: Đang render video Manim...")
    cmd_manim = [
        sys.executable,
        "-m",
        "manim",
        quality_flag.replace("p", ""),  # tránh tự mở trình phát
        str(base_dir / "manim_simulation.py"),
        "ParabolArchOptimization",
    ]
    subprocess.run(cmd_manim, check=True, cwd=str(base_dir))

    # Tạo audio ghép có khoảng lặng khớp từng phân cảnh bằng ffmpeg
    print("4/4: Đang ghép âm thanh thuyết minh vào video_hoan_chinh.mp4...")
    concat_wav = audio_dir / "full_narration.wav"
    filter_parts = []
    inputs = []
    for idx, (mp3, dur) in enumerate(zip(mp3_paths, durations)):
        inputs.extend(["-i", str(mp3)])
        filter_parts.append(f"[{idx}:a]apad=whole_dur={dur:.3f}[a{idx}]")
    concat_labels = "".join(f"[a{i}]" for i in range(len(mp3_paths)))
    filter_complex = ";".join(filter_parts) + f";{concat_labels}concat=n={len(mp3_paths)}:v=0:a=1[aout]"

    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", filter_complex, "-map", "[aout]", str(concat_wav)],
        check=True,
    )

    # Tìm file mp4 mới nhất do Manim tạo
    mp4_candidates = sorted(
        (base_dir / "media" / "videos").rglob("ParabolArchOptimization.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not mp4_candidates:
        raise FileNotFoundError("Không tìm thấy file ParabolArchOptimization.mp4 sau khi render Manim.")

    silent_mp4 = mp4_candidates[0]
    final_mp4 = base_dir / "video_hoan_chinh.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(silent_mp4),
            "-i",
            str(concat_wav),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-shortest",
            str(final_mp4),
        ],
        check=True,
    )
    print(f"Hoàn tất! Video cuối cùng: {final_mp4}")


if __name__ == "__main__":
    # Cho phép xuất subtitles.srt ngay cả khi chạy offline
    write_srt_file(load_segment_durations(), Path(__file__).with_name("subtitles.srt"))
    if "--build-video" in sys.argv:
        build_complete_video("-qh")
