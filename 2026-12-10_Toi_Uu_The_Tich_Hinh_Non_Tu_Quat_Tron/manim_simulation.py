import contextlib
import json
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np
from manim import *

# Tách riêng:
# - text: giữ nguyên ký hiệu toán học chuẩn để hiển thị trên phụ đề và subtitles.srt
# - tts_text: phiên âm tiếng Việt tự nhiên để gTTS đọc chuẩn xác
NARRATION_SEGMENTS = [
    {
        "id": 1,
        "text": "Chào mừng các em đến với bài toán tối ưu thể tích khối nón gò từ tấm tôn hình quạt tròn.",
        "tts_text": "Chào mừng các em đến với bài toán tối ưu thể tích khối nón gò từ tấm tôn hình quạt tròn.",
        "default_dur": 5.5,
    },
    {
        "id": 2,
        "text": "Tấm tôn tròn bán kính R = 6 dm cuộn thành mặt xung quanh hình nón nên đường sinh l = 6 dm.",
        "tts_text": "Tấm tôn tròn bán kính Rờ bằng sáu đề xi mét cuộn thành mặt xung quanh hình nón nên đường sinh e lờ bằng sáu đề xi mét.",
        "default_dur": 7.6,
    },
    {
        "id": 3,
        "text": "Chiều cao nón h = √(36 − r²), suy ra thể tích V(r) = (1/3)πr²√(36 − r²).",
        "tts_text": "Chiều cao nón hát bằng căn bậc hai của ba mươi sáu trừ rờ bình, suy ra thể tích Vê rờ bằng một phần ba pi rờ bình nhân căn của ba mươi sáu trừ rờ bình.",
        "default_dur": 8.4,
    },
    {
        "id": 4,
        "text": "Khi tăng bán kính r từ 1,5 đến 5,7 dm, góc quạt mở rộng, nón thấp dần và thể tích V(r) đạt một đỉnh cực đại.",
        "tts_text": "Khi tăng bán kính rờ từ một phẩy năm đến năm phẩy bảy đề xi mét, góc quạt mở rộng, nón thấp dần và thể tích Vê rờ đạt một đỉnh cực đại.",
        "default_dur": 8.2,
    },
    {
        "id": 5,
        "text": "Xét hàm f(r) = 36r⁴ − r⁶, đạo hàm f'(r) = 6r³(24 − r²) = 0 cho r = 2√6 ≈ 4,90 dm.",
        "tts_text": "Xét hàm ép rờ bằng ba mươi sáu rờ mũ bốn trừ rờ mũ sáu, đạo hàm ép phẩy rờ bằng sáu rờ lập nhân hai mươi tư trừ rờ bình bằng không, cho rờ bằng hai căn sáu, xấp xỉ bốn phẩy chín không đề xi mét.",
        "default_dur": 9.0,
    },
    {
        "id": 6,
        "text": "Khi r = 2√6 dm và h = 2√3 dm, thể tích lớn nhất đạt V_max = 16√3π ≈ 87,06 dm³.",
        "tts_text": "Khi rờ bằng hai căn sáu đề xi mét và hát bằng hai căn ba đề xi mét, thể tích lớn nhất đạt Vê mắc bằng mười sáu căn ba pi, xấp xỉ tám mươi bảy phẩy không sáu đề xi mét khối.",
        "default_dur": 8.4,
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


class ConeFromSectorOptimization(Scene):
    """
    Video minh họa Toán 12 (GDPT 2018):
    Tối ưu thể tích khối nón cuộn từ hình quạt tròn bán kính R = 6 dm.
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
            "TỐI ƯU THỂ TÍCH KHỐI NÓN TỪ QUẠT TRÒN",
            font_size=22,
            weight=BOLD,
            color="#38BDF8",
        )
        subtitle_hdr = Text(
            "Toán 12 (GDPT 2018) • Ứng dụng đạo hàm",
            font_size=15,
            color="#94A3B8",
        )
        header = VGroup(title, subtitle_hdr).arrange(RIGHT, buff=0.45).to_edge(UP, buff=0.18)
        if header.width > 13.4:
            header.scale_to_fit_width(13.4)

        top_line = Line(LEFT * 6.85, RIGHT * 6.85, color="#334155", stroke_width=1.5).move_to(UP * 3.22)
        mid_line = Line(UP * 3.15, DOWN * 2.72, color="#334155", stroke_width=1.5).move_to(LEFT * 0.12 + UP * 0.21)

        # PHÂN CẢNH 1
        d1 = durations[0]
        show_subtitle(NARRATION_SEGMENTS[0]["text"], run_time=0.25)
        self.play(FadeIn(header), Create(top_line), Create(mid_line), run_time=1.0)
        self.wait(max(0.2, d1 - 1.25))

        # ==================== BÊN TRÁI (TRÊN): QUẠT TRÒN 2D + KHỐI NÓN 3D ====================
        R_VAL = 6.0
        r_tracker = ValueTracker(3.0)

        def cone_vol(rv):
            return (np.pi / 3.0) * (rv**2) * np.sqrt(max(0.0, R_VAL**2 - rv**2))

        def build_sector_and_cone():
            rv = r_tracker.get_value()
            hv = np.sqrt(max(0.0, R_VAL**2 - rv**2))
            alpha = (2.0 * np.pi * rv) / R_VAL  # góc ở tâm quạt (rad)

            # 1) Quạt tròn bên trái (-5.2, 1.88)
            sec_center = np.array([-5.25, 1.88, 0.0])
            sec_r = 0.88
            ghost_circle = DashedVMobject(
                Circle(radius=sec_r, color="#64748B", stroke_width=1.4).move_to(sec_center),
                num_dashes=24,
            )
            used_sector = Sector(
                radius=sec_r,
                angle=alpha,
                start_angle=0.0,
                fill_color="#0EA5E9",
                fill_opacity=0.28,
                stroke_color="#38BDF8",
                stroke_width=2.4,
            ).move_arc_center_to(sec_center)
            sec_lbl = Text(f"α ≈ {np.degrees(alpha):.0f}°", font_size=12, weight=BOLD, color="#7DD3FC")
            sec_lbl.next_to(sec_center + DOWN * sec_r, DOWN, buff=0.08)

            # Mũi tên chuyển tiếp
            arrow = Arrow(np.array([-4.15, 1.88, 0.0]), np.array([-3.65, 1.88, 0.0]), buff=0, color="#F97316", stroke_width=3)

            # 2) Hình nón chuẩn nét khuất bên phải (-2.15, y_base)
            scale_c = 0.22
            rx = max(0.28, rv * scale_c)
            ry = rx * 0.25
            h_vis = max(0.25, hv * scale_c)

            base_c = np.array([-2.15, 1.15, 0.0])
            apex = base_c + np.array([0.0, h_vis, 0.0])
            left_pt = base_c + LEFT * rx
            right_pt = base_c + RIGHT * rx

            cone_fill = Polygon(
                apex, left_pt, right_pt,
                fill_color="#0EA5E9",
                fill_opacity=0.14,
                stroke_width=0,
            )
            # Nửa sau đáy nón (che khuất -> NÉT ĐỨT)
            back_arc = DashedVMobject(
                ParametricFunction(
                    lambda th: base_c + np.array([rx * np.cos(th), ry * np.sin(th), 0.0]),
                    t_range=[0.0, np.pi],
                    color="#38BDF8",
                    stroke_width=1.8,
                ),
                num_dashes=14,
            )
            # Nửa trước đáy nón (nhìn thấy -> NÉT LIỀN)
            front_arc = ParametricFunction(
                lambda th: base_c + np.array([rx * np.cos(th), ry * np.sin(th), 0.0]),
                t_range=[np.pi, 2.0 * np.pi],
                color="#38BDF8",
                stroke_width=2.6,
            )
            # Hai đường sinh biên (NÉT LIỀN)
            edge_l = Line(apex, left_pt, color="#38BDF8", stroke_width=2.6)
            edge_r = Line(apex, right_pt, color="#38BDF8", stroke_width=2.6)
            # Đường cao & bán kính bên trong (NÉT ĐỨT)
            h_line = DashedLine(apex, base_c, color="#94A3B8", stroke_width=2.0)
            r_line = DashedLine(base_c, right_pt, color="#F97316", stroke_width=2.2)

            dot_s = Dot(apex, color="#E2E8F0", radius=0.05)
            dot_o = Dot(base_c, color="#E2E8F0", radius=0.05)

            lbl_r = Text(f"r = {rv:.2f}", font_size=12, weight=BOLD, color="#F97316")
            lbl_r.next_to(base_c + DOWN * ry, DOWN, buff=0.08)

            lbl_h = Text(f"h = {hv:.2f}", font_size=12, weight=BOLD, color="#FDE047")
            lbl_h.next_to(right_pt + UP * (h_vis * 0.45), RIGHT, buff=0.14)

            return VGroup(
                ghost_circle, used_sector, sec_lbl, arrow,
                cone_fill, back_arc, front_arc, edge_l, edge_r,
                h_line, r_line, dot_s, dot_o, lbl_r, lbl_h
            )

        geo_mob = always_redraw(build_sector_and_cone)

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
            hv = np.sqrt(max(0.0, R_VAL**2 - rv**2))
            vv = cone_vol(rv)
            grp = VGroup(
                Text("r =", font_size=14, color="#F97316"),
                Text(f"{rv:.2f}dm", font_size=14, weight=BOLD, color="#F97316"),
                Text("| h =", font_size=14, color="#94A3B8"),
                Text(f"{hv:.2f}dm", font_size=14, weight=BOLD, color="#FDE047"),
                Text("| V =", font_size=14, color="#94A3B8"),
                Text(f"{vv:.2f}dm³", font_size=14, weight=BOLD, color="#10B981"),
            ).arrange(RIGHT, buff=0.08)
            grp.move_to(readout_bg.get_center())
            return grp

        readout_grp = always_redraw(build_readout)

        # Bước 1 bên phải
        s1_title = Text("Bước 1: Liên hệ hình học", font_size=16, weight=BOLD, color="#38BDF8")
        s1_l1 = Text("Đường sinh l = R = 6 dm,  0 < r < 6", font_size=14, color="#CBD5E1")
        s1_l2 = Text("⇒ Chiều cao nón: h = √(36 − r²)", font_size=15, weight=BOLD, color="#FDE047")
        s1_grp = VGroup(s1_title, s1_l1, s1_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s1_grp.move_to(np.array([3.3, 2.55, 0.0])).align_to(np.array([0.15, 0, 0]), LEFT)

        # PHÂN CẢNH 2
        d2 = durations[1]
        show_subtitle(NARRATION_SEGMENTS[1]["text"], run_time=0.25)
        self.play(FadeIn(geo_mob, readout_bg, readout_grp), FadeIn(s1_grp, shift=RIGHT * 0.15), run_time=1.3)
        self.wait(max(0.2, d2 - 1.55))

        # ==================== BÊN TRÁI (DƯỚI): ĐỒ THỊ V(r) ====================
        v_axes = Axes(
            x_range=[0, 6.4, 1],
            y_range=[0, 100, 25],
            x_length=5.0,
            y_length=1.85,
            axis_config={"color": "#64748B", "stroke_width": 1.8, "include_tip": True, "include_numbers": False},
        ).move_to(np.array([-3.55, -1.35, 0.0]))

        r_opt = 2.0 * np.sqrt(6.0)
        v_max = cone_vol(r_opt)

        v_ticks = VGroup(
            Text("0", font_size=11, color="#CBD5E1").next_to(v_axes.c2p(0, 0), DOWN, buff=0.07),
            Text("3", font_size=11, color="#CBD5E1").next_to(v_axes.c2p(3, 0), DOWN, buff=0.07),
            Text("4.90", font_size=11, weight=BOLD, color="#10B981").next_to(v_axes.c2p(r_opt, 0), DOWN, buff=0.07),
            Text("6", font_size=11, color="#CBD5E1").next_to(v_axes.c2p(6, 0), DOWN, buff=0.07),
            Text("87.1", font_size=11, weight=BOLD, color="#10B981").next_to(v_axes.c2p(0, v_max), LEFT, buff=0.08),
            Text("r (dm)", font_size=12, color="#94A3B8").next_to(v_axes.x_axis.get_end(), RIGHT, buff=0.05),
            Text("V(r)", font_size=12, color="#94A3B8").next_to(v_axes.y_axis.get_end(), RIGHT, buff=0.06),
        )

        v_curve = v_axes.plot(cone_vol, x_range=[0.05, 5.99], color="#38BDF8", stroke_width=3.2)
        v_dot = always_redraw(lambda: Dot(v_axes.c2p(r_tracker.get_value(), cone_vol(r_tracker.get_value())), color="#FDE047", radius=0.08))

        # Bước 2 bên phải
        s2_title = Text("Bước 2: Hàm thể tích khối nón V(r)", font_size=16, weight=BOLD, color="#38BDF8")
        s2_l1 = VGroup(
            Text("V(r) =", font_size=14, color=WHITE),
            make_fraction(Text("1", font_size=12, color=WHITE), Text("3", font_size=12, color=WHITE), color=WHITE),
            Text("πr²√(36 − r²) =", font_size=14, color=WHITE),
            make_fraction(Text("π", font_size=13, color="#FDE047"), Text("3", font_size=12, color="#FDE047"), color="#FDE047"),
            Text("√(36r⁴ − r⁶)", font_size=14, color="#FDE047"),
        ).arrange(RIGHT, buff=0.06)
        s2_grp = VGroup(s2_title, s2_l1).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s2_grp.next_to(s1_grp, DOWN, aligned_edge=LEFT, buff=0.22)

        # PHÂN CẢNH 3
        d3 = durations[2]
        show_subtitle(NARRATION_SEGMENTS[2]["text"], run_time=0.25)
        self.play(Create(v_axes), FadeIn(v_ticks), Create(v_curve), FadeIn(v_dot), FadeIn(s2_grp, shift=RIGHT * 0.15), run_time=1.5)
        self.wait(max(0.2, d3 - 1.75))

        # PHÂN CẢNH 4: Quét bán kính từ 1.5 -> 5.7
        d4 = durations[3]
        show_subtitle(NARRATION_SEGMENTS[3]["text"], run_time=0.25)
        self.play(r_tracker.animate.set_value(1.5), run_time=1.3)
        self.play(r_tracker.animate.set_value(5.7), run_time=2.2)
        self.wait(max(0.2, d4 - 3.75))

        # ==================== BƯỚC 3: ĐẠO HÀM & CỰC ĐẠI ====================
        s3_title = Text("Bước 3: Khảo sát f(r) = 36r⁴ − r⁶", font_size=16, weight=BOLD, color="#38BDF8")
        s3_l1 = Text("f'(r) = 144r³ − 6r⁵ = 6r³(24 − r²) = 0", font_size=14, color="#CBD5E1")
        s3_l2 = Text("⇔ r = 2√6 ≈ 4.90 dm  ⇒  h = 2√3 ≈ 3.46 dm", font_size=14, weight=BOLD, color="#10B981")
        s3_grp = VGroup(s3_title, s3_l1, s3_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s3_grp.next_to(s2_grp, DOWN, aligned_edge=LEFT, buff=0.22)

        max_pt = v_axes.c2p(r_opt, v_max)
        max_dot = Dot(max_pt, color="#10B981", radius=0.09)
        max_vline = DashedLine(v_axes.c2p(r_opt, 0), max_pt, color="#10B981", stroke_width=1.6)
        max_badge = Text("Max ≈ 87.06", font_size=13, weight=BOLD, color="#10B981").next_to(max_dot, UP, buff=0.08)

        # PHÂN CẢNH 5
        d5 = durations[4]
        show_subtitle(NARRATION_SEGMENTS[4]["text"], run_time=0.25)
        self.play(FadeIn(s3_grp, shift=RIGHT * 0.15), run_time=1.3)
        self.play(r_tracker.animate.set_value(r_opt), run_time=1.8)
        self.play(FadeIn(max_dot, max_badge), Create(max_vline), run_time=0.7)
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
            "V_max = 16√3π ≈ 87.06 dm³  (α ≈ 293.9°)",
            font_size=15,
            weight=BOLD,
            color="#6EE7B7",
        ).move_to(res_box.get_center())
        res_grp = VGroup(res_box, res_txt).next_to(s3_grp, DOWN, aligned_edge=LEFT, buff=0.22)

        # PHÂN CẢNH 6
        d6 = durations[5]
        show_subtitle(NARRATION_SEGMENTS[5]["text"], run_time=0.25)
        self.play(FadeIn(res_grp), Indicate(max_dot, color="#FDE047"), run_time=1.2)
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
        [sys.executable, "-m", "manim", quality_flag, str(base_dir / "manim_simulation.py"), "ConeFromSectorOptimization"],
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
        (base_dir / "media" / "videos").rglob("ConeFromSectorOptimization.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not mp4_candidates:
        raise FileNotFoundError("Không tìm thấy ConeFromSectorOptimization.mp4 sau khi render Manim.")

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
