import asyncio
import json
import subprocess
import sys
import wave
import contextlib
from pathlib import Path

import numpy as np
from manim import *

NARRATION_SEGMENTS = [
    {
        "id": 1,
        "text": "Chào mừng các em đến với bài toán thực tế O ích y zét: đường bay flycam và vùng phủ sóng radar.",
        "default_dur": 5.2,
    },
    {
        "id": 2,
        "text": "Trạm radar tại I tọa độ 1, 3, 5 có vùng phủ sóng hình cầu bán kính R bằng 5 kilômét.",
        "default_dur": 6.5,
    },
    {
        "id": 3,
        "text": "Flycam xuất phát tại A và bay thẳng đều theo tham số t, ta lập được bình phương khoảng cách I M bình.",
        "default_dur": 7.2,
    },
    {
        "id": 4,
        "text": "Biến đổi thành hằng đẳng thức 9 nhân t trừ 2 tất cả bình cộng 9, ta thấy khoảng cách nhỏ nhất bằng 3 tại t bằng 2 phút.",
        "default_dur": 8.0,
    },
    {
        "id": 5,
        "text": "Giải bất phương trình I M bình nhỏ hơn hoặc bằng 25, flycam vào vùng phủ sóng từ 2 phần 3 đến 10 phần 3 phút.",
        "default_dur": 8.0,
    },
    {
        "id": 6,
        "text": "Như vậy tổng thời gian trong vùng quét là 8 phần 3 phút và quãng đường bay bên trong mặt cầu dài 8 kilômét.",
        "default_dur": 7.8,
    },
]

TIMING_FILE = Path(__file__).with_name("narration_timings.json")


def get_ffmpeg_bin():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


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


class FlycamRadarOxyz(Scene):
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
            "ỨNG DỤNG OXYZ: ĐƯỜNG BAY FLYCAM & RADAR",
            font_size=22,
            weight=BOLD,
            color="#38BDF8",
        )
        subtitle_hdr = Text(
            "Toán 12 (GDPT 2018) • Đường thẳng & Mặt cầu",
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

        # ==================== BÊN TRÁI (TRÊN): MẶT CẦU RADAR & QUỸ ĐẠO ====================
        center_i = np.array([-3.35, 1.85, 0.0])
        scale_km = 0.20
        r_vis = 5.0 * scale_km

        # Đường tròn bao ngoài mặt cầu: luôn NÉT LIỀN
        sphere_fill = Circle(
            radius=r_vis,
            fill_color="#0EA5E9",
            fill_opacity=0.14,
            stroke_color="#38BDF8",
            stroke_width=2.6,
        ).move_to(center_i)

        # Đường xích đạo không gian: nửa sau (góc 0 -> PI) NÉT ĐỨT, nửa trước (PI -> 2*PI) NÉT LIỀN
        eq_ry = 0.28 * r_vis
        back_arc = ParametricFunction(
            lambda t: center_i + np.array([r_vis * np.cos(t), eq_ry * np.sin(t), 0.0]),
            t_range=[0, PI],
            color="#38BDF8",
            stroke_width=1.4,
        )
        equator_back = DashedVMobject(back_arc, num_dashes=14, dashed_ratio=0.55)
        equator_front = ParametricFunction(
            lambda t: center_i + np.array([r_vis * np.cos(t), eq_ry * np.sin(t), 0.0]),
            t_range=[PI, TAU],
            color="#38BDF8",
            stroke_width=1.6,
        )
        equator = VGroup(equator_back, equator_front)

        angle = 16 * DEGREES
        e_dir = np.array([np.cos(angle), np.sin(angle), 0.0])
        e_perp = np.array([np.sin(angle), -np.cos(angle), 0.0])

        def flycam_pos(t_val):
            return center_i + (3.0 * scale_km) * e_perp + ((t_val - 2.0) * 3.0 * scale_km) * e_dir

        h_pos = flycam_pos(2.0)
        m_enter = flycam_pos(2.0 / 3.0)
        n_exit = flycam_pos(10.0 / 3.0)
        a_start = flycam_pos(0.0)

        # Quy tắc khuất hình học không gian:
        # - Ngoài mặt cầu (trước M và sau N): NÉT LIỀN
        # - Bên trong mặt cầu (dây cung MN, đường cao IH, bán kính IN): NÉT ĐỨT
        flight_outside_1 = Line(flycam_pos(-0.3), m_enter, color="#94A3B8", stroke_width=2.2)
        flight_outside_2 = Line(n_exit, flycam_pos(4.2), color="#94A3B8", stroke_width=2.2)
        flight_line = VGroup(flight_outside_1, flight_outside_2)

        chord_mn = DashedLine(m_enter, n_exit, color="#10B981", stroke_width=3.5, dash_length=0.10)
        ih_line = DashedLine(center_i, h_pos, color="#FDE047", stroke_width=2.0, dash_length=0.08)
        r_line = DashedLine(center_i, n_exit, color="#CBD5E1", stroke_width=1.8, dash_length=0.08)

        dot_i = Dot(center_i, color="#38BDF8", radius=0.07)
        # Đặt nhãn I(1;3;5) lệch lên trên trái để không bị nét đứt xích đạo cắt ngang chữ
        lbl_i = Text("I(1;3;5)", font_size=13, weight=BOLD, color="#38BDF8").next_to(dot_i, UP + LEFT * 0.25, buff=0.14)
        dot_a = Dot(a_start, color="#E2E8F0", radius=0.06)
        lbl_a = Text("A(t=0)", font_size=12, color="#CBD5E1").next_to(dot_a, DOWN, buff=0.07)
        dot_h = Dot(h_pos, color="#FDE047", radius=0.065)
        lbl_h = Text("H", font_size=12, weight=BOLD, color="#FDE047").next_to(dot_h, DOWN, buff=0.07)
        dot_m = Dot(m_enter, color="#10B981", radius=0.065)
        dot_n = Dot(n_exit, color="#10B981", radius=0.065)
        lbl_r = Text("R=5", font_size=12, color="#CBD5E1").next_to(r_line.get_center(), UP, buff=0.05)

        t_tracker = ValueTracker(0.0)

        def dist_im(t_val):
            return 3.0 * np.sqrt((t_val - 2.0) ** 2 + 1.0)

        flycam_dot = always_redraw(lambda: Dot(flycam_pos(t_tracker.get_value()), color="#F97316", radius=0.09))
        im_live_line = always_redraw(
            lambda: DashedLine(center_i, flycam_pos(t_tracker.get_value()), color="#F97316", stroke_width=2.2, dash_length=0.09)
        )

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
            dv = dist_im(tv)
            inside = dv <= 5.0 + 1e-6
            st_txt = "TRONG RADAR" if inside else "NGOÀI RADAR"
            st_col = "#10B981" if inside else "#F97316"
            grp = VGroup(
                Text("t =", font_size=14, color="#38BDF8"),
                Text(f"{tv:.2f}p", font_size=14, weight=BOLD, color="#38BDF8"),
                Text("| IM =", font_size=14, color="#94A3B8"),
                Text(f"{dv:.2f}km", font_size=14, weight=BOLD, color="#FDE047"),
                Text("|", font_size=14, color="#64748B"),
                Text(st_txt, font_size=13, weight=BOLD, color=st_col),
            ).arrange(RIGHT, buff=0.08)
            grp.move_to(readout_bg.get_center())
            return grp

        readout_grp = always_redraw(build_readout)

        # Bước 1 bên phải
        s1_title = Text("Bước 1: Mặt cầu Radar & Quỹ đạo M(t)", font_size=16, weight=BOLD, color="#38BDF8")
        s1_l1 = Text("(S): (x−1)² + (y−3)² + (z−5)² = 25   (R = 5)", font_size=14, color="#CBD5E1")
        s1_l2 = Text("M(t) = (1+t ; −3+2t ; 2+2t),  v = |u| = 3 km/phút", font_size=14, color="#FDE047")
        s1_grp = VGroup(s1_title, s1_l1, s1_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s1_grp.move_to(np.array([3.3, 2.55, 0.0])).align_to(np.array([0.15, 0, 0]), LEFT)

        # PHÂN CẢNH 2
        d2 = durations[1]
        show_subtitle(NARRATION_SEGMENTS[1]["text"], run_time=0.25)
        self.play(FadeIn(sphere_fill, equator, dot_i, lbl_i, r_line, lbl_r), FadeIn(s1_title, s1_l1), run_time=1.3)
        self.wait(max(0.2, d2 - 1.55))

        # ==================== BÊN TRÁI (DƯỚI): ĐỒ THỊ KHOẢNG CÁCH IM(t) ====================
        dist_axes = Axes(
            x_range=[0, 4.3, 1],
            y_range=[0, 7.5, 2],
            x_length=5.1,
            y_length=1.85,
            axis_config={"color": "#64748B", "stroke_width": 1.8, "include_tip": True, "include_numbers": False},
        ).move_to(np.array([-3.55, -1.35, 0.0]))

        dist_ticks = VGroup(
            Text("0", font_size=12, color="#CBD5E1").next_to(dist_axes.c2p(0, 0), DOWN, buff=0.07),
            Text("2/3", font_size=11, color="#10B981").next_to(dist_axes.c2p(2 / 3, 0), DOWN, buff=0.07),
            Text("2", font_size=12, color="#FDE047").next_to(dist_axes.c2p(2, 0), DOWN, buff=0.07),
            Text("10/3", font_size=11, color="#10B981").next_to(dist_axes.c2p(10 / 3, 0), DOWN, buff=0.07),
            Text("3", font_size=12, color="#FDE047").next_to(dist_axes.c2p(0, 3), LEFT, buff=0.08),
            Text("5", font_size=12, color="#10B981").next_to(dist_axes.c2p(0, 5), LEFT, buff=0.08),
            Text("t (phút)", font_size=12, color="#94A3B8").next_to(dist_axes.x_axis.get_end(), RIGHT, buff=0.05),
            Text("IM(t)", font_size=12, color="#94A3B8").next_to(dist_axes.y_axis.get_end(), RIGHT, buff=0.06),
        )

        dist_curve = dist_axes.plot(dist_im, x_range=[0, 4], color="#38BDF8", stroke_width=3)
        r_thresh = DashedLine(dist_axes.c2p(0, 5), dist_axes.c2p(4.1, 5), color="#10B981", stroke_width=1.8)
        dist_dot = always_redraw(lambda: Dot(dist_axes.c2p(t_tracker.get_value(), dist_im(t_tracker.get_value())), color="#F97316", radius=0.075))

        # PHÂN CẢNH 3
        s2_title = Text("Bước 2: Hàm khoảng cách IM²(t)", font_size=16, weight=BOLD, color="#38BDF8")
        s2_l1 = Text("Vectơ IM = (t ; 2t−6 ; 2t−3)", font_size=14, color="#CBD5E1")
        s2_l2 = Text("IM²(t) = 9t² − 36t + 45 = 9(t−2)² + 9", font_size=15, weight=BOLD, color="#FDE047")
        s2_grp = VGroup(s2_title, s2_l1, s2_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s2_grp.next_to(s1_grp, DOWN, aligned_edge=LEFT, buff=0.20)

        d3 = durations[2]
        show_subtitle(NARRATION_SEGMENTS[2]["text"], run_time=0.25)
        self.play(
            FadeIn(s1_l2),
            Create(flight_line),
            Create(chord_mn),
            FadeIn(dot_m, dot_n, dot_a, lbl_a, flycam_dot, im_live_line, readout_bg, readout_grp),
            Create(dist_axes),
            FadeIn(dist_ticks),
            Create(dist_curve),
            Create(r_thresh),
            FadeIn(dist_dot),
            run_time=1.5,
        )
        self.play(FadeIn(s2_grp, shift=RIGHT * 0.15), run_time=0.9)
        self.wait(max(0.2, d3 - 2.65))

        # PHÂN CẢNH 4
        s3_title = Text("Bước 3: Vị trí gần radar nhất", font_size=16, weight=BOLD, color="#38BDF8")
        s3_l1 = Text("IM²(t) ≥ 9  ⇒  IM_min = 3 km tại t = 2 phút, H(3;1;6)", font_size=14, weight=BOLD, color="#10B981")
        s3_grp = VGroup(s3_title, s3_l1).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s3_grp.next_to(s2_grp, DOWN, aligned_edge=LEFT, buff=0.20)

        d4 = durations[3]
        show_subtitle(NARRATION_SEGMENTS[3]["text"], run_time=0.25)
        self.play(t_tracker.animate.set_value(2.0), run_time=2.2)
        self.play(Create(ih_line), FadeIn(dot_h, lbl_h, s3_grp), run_time=1.0)
        self.wait(max(0.2, d4 - 3.45))

        # PHÂN CẢNH 5
        s4_title = Text("Bước 4: Giao cắt vùng phủ sóng (IM² ≤ 25)", font_size=16, weight=BOLD, color="#38BDF8")
        s4_l1 = VGroup(
            Text("9(t−2)² + 9 ≤ 25  ⇔ ", font_size=14, color="#CBD5E1"),
            make_fraction(Text("2", font_size=12, color="#10B981"), Text("3", font_size=12, color="#10B981"), color="#10B981"),
            Text("≤ t ≤", font_size=14, color="#10B981"),
            make_fraction(Text("10", font_size=12, color="#10B981"), Text("3", font_size=12, color="#10B981"), color="#10B981"),
        ).arrange(RIGHT, buff=0.07)
        s4_grp = VGroup(s4_title, s4_l1).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        s4_grp.next_to(s3_grp, DOWN, aligned_edge=LEFT, buff=0.20)

        d5 = durations[4]
        show_subtitle(NARRATION_SEGMENTS[4]["text"], run_time=0.25)
        self.play(FadeIn(s4_grp, shift=RIGHT * 0.15), chord_mn.animate.set_color("#34D399"), run_time=1.1)
        self.play(t_tracker.animate.set_value(10.0 / 3.0), run_time=1.8)
        self.play(t_tracker.animate.set_value(4.0), run_time=0.8)
        self.wait(max(0.2, d5 - 3.95))

        # PHÂN CẢNH 6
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
            "Thời gian trong radar: 8/3 phút  |  Độ dài MN = 8 km",
            font_size=15,
            weight=BOLD,
            color="#6EE7B7",
        ).move_to(res_box.get_center())
        res_grp = VGroup(res_box, res_txt).next_to(s4_grp, DOWN, aligned_edge=LEFT, buff=0.22)

        d6 = durations[5]
        show_subtitle(NARRATION_SEGMENTS[5]["text"], run_time=0.25)
        self.play(FadeIn(res_grp), Indicate(chord_mn, color="#FDE047"), run_time=1.2)
        self.wait(max(0.5, d6 - 1.45))


async def synthesize_all_tts(audio_dir: Path, ffmpeg_bin: str, voice: str = "vi-VN-NamMinhNeural"):
    import edge_tts

    audio_dir.mkdir(parents=True, exist_ok=True)
    durations = []
    wav_paths = []
    for seg in NARRATION_SEGMENTS:
        out_mp3 = audio_dir / f"seg_{seg['id']:02d}.mp3"
        out_wav = audio_dir / f"seg_{seg['id']:02d}.wav"

        # Tải với cơ chế thử lại tối đa 3 lần nếu file bị 0 KB
        for attempt in range(3):
            if out_mp3.exists() and out_mp3.stat().st_size > 1024:
                break
            if out_mp3.exists():
                out_mp3.unlink()
            try:
                await edge_tts.Communicate(seg["text"], voice).save(str(out_mp3))
            except Exception:
                pass
            if out_mp3.exists() and out_mp3.stat().st_size > 1024:
                break
            await asyncio.sleep(1.5)

        if not out_mp3.exists() or out_mp3.stat().st_size <= 1024:
            raise RuntimeError(f"Không thể tải giọng đọc cho phân cảnh {seg['id']} sau 3 lần thử.")

        await asyncio.sleep(0.5)  # Nghỉ 0.5s giữa các câu để tránh bị Microsoft chặn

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

    print("1/4 Đang tạo giọng đọc tiếng Việt (edge-tts)...")
    durations, wav_paths = asyncio.run(synthesize_all_tts(audio_dir, ffmpeg_bin))
    TIMING_FILE.write_text(json.dumps(durations, ensure_ascii=False, indent=2), encoding="utf-8")
    write_srt_file(durations, base_dir / "subtitles.srt")

    print(f"2/4 Đang render video Manim chất lượng cao ({quality_flag})...")
    subprocess.run(
        [sys.executable, "-m", "manim", quality_flag, str(base_dir / "manim_simulation.py"), "FlycamRadarOxyz"],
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
        (base_dir / "media" / "videos").rglob("FlycamRadarOxyz.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not mp4_candidates:
        raise FileNotFoundError("Không tìm thấy FlycamRadarOxyz.mp4 sau khi render Manim.")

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