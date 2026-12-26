import asyncio
import os
from pathlib import Path

import edge_tts
import numpy as np
from gtts import gTTS
from mutagen.mp3 import MP3
from manim import *
from manim_slides import Slide

# ==============================================================================
# 1. CAU HINH MAU SAC, AM THANH & XELATEX TIENG VIET (WINDOWS-SAFE)
# ==============================================================================
BG_CREAM = "#F6F2E9"
BG_DARK = "#0B1324"
INK_DARK = "#0F172A"
INK_LIGHT = "#F8FAFC"
C_RED = "#DC2626"
C_GOLD = "#F59E0B"
C_BLUE = "#2563EB"
C_GREEN = "#16A34A"
C_GRAY = "#64748B"

# Dat True de dung gTTS truc tiep (khong bao gio bi loi 1006 va render nhanh)
# Dat False neu muon thu edge-tts truoc (chi thu 1 lan, loi la chuyen ngay gTTS)
USE_GTTS_ONLY = True
TTS_VOICE = "vi-VN-NamMinhNeural"  # Hoac "vi-VN-HoaiMyNeural"

AUDIO_DIR = Path("tts_audio")
AUDIO_DIR.mkdir(exist_ok=True)

VI_TEX = TexTemplate(
    tex_compiler="xelatex",
    output_format=".xdv",
    preamble=r"""
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{fontspec}
\usepackage{polyglossia}
\setdefaultlanguage{vietnamese}
\setmainfont{Times New Roman}
""",
)


def vi(text: str, size: float = 28, color: str = INK_DARK) -> Tex:
    return Tex(text, tex_template=VI_TEX, font_size=size, color=color)


def mt(latex: str, size: float = 32, color: str = INK_DARK) -> MathTex:
    return MathTex(latex, tex_template=VI_TEX, font_size=size, color=color)


# ==============================================================================
# 2. XU LY AM THANH AUDIO-FIRST (KHONG TREO 1006) & XUAT PHU DE SRT
# ==============================================================================
def create_voiceover(text: str, index: int) -> tuple[str, float]:
    filepath = AUDIO_DIR / f"scene_{index:02d}.mp3"
    if not (filepath.exists() and filepath.stat().st_size > 0):
        success = False
        if not USE_GTTS_ONLY:
            try:
                async def _gen():
                    comm = edge_tts.Communicate(text, TTS_VOICE, rate="+5%")
                    await comm.save(str(filepath))

                asyncio.run(_gen())
                if filepath.exists() and filepath.stat().st_size > 0:
                    success = True
            except Exception as e:
                print(f"[TTS] edge-tts loi ({e}), chuyen ngay sang gTTS!")

        if not success:
            tts = gTTS(text=text, lang="vi", slow=False)
            tts.save(str(filepath))

    duration = float(MP3(str(filepath)).info.length)
    return str(filepath), duration


def fmt_srt_time(seconds: float) -> str:
    ms = int(round((seconds - int(seconds)) * 1000))
    total_s = int(seconds)
    h, rem = divmod(total_s, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def export_srt(logs: list[dict], out_path: str = "captions.srt"):
    lines = []
    for i, item in enumerate(logs, start=1):
        lines.append(str(i))
        lines.append(f"{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}")
        lines.append(item["caption"])
        lines.append("")
    Path(out_path).write_text("\n".join(lines), encoding="utf-8")


# ==============================================================================
# 3. KICH BAN 2 LOP: SPOKEN (VAN NOI TTS) & CAPTION (PHU DE SRT)
# ==============================================================================
SCRIPT = [
    {
        "id": 1,
        "spoken": (
            "Một chiếc drone cất cánh bay xuyên qua vùng phủ sóng của trạm Mờ. "
            "Bài toán Ô ích y dét này trông rất quen thuộc, nhưng có tới hai cái bẫy "
            "khiến học sinh dễ mất điểm ở câu Đúng Sai. Cùng kiểm tra ngay nhé!"
        ),
        "caption": "Một chiếc drone bay xuyên qua vùng phủ sóng trạm M. Bài toán Oxyz này có 2 cái bẫy ở câu Đúng/Sai!",
    },
    {
        "id": 2,
        "spoken": (
            "Đầu tiên là ý a. Đường bay của drone đi qua điểm A tọa độ một, hai, không "
            "và có vectơ chỉ phương chính là vectơ vận tốc v bằng hai, trừ một, hai. "
            "Ghép vào công thức phương trình tham số, ta thấy khớp hoàn toàn. Vậy ý a là Đúng!"
        ),
        "caption": "Ý a: Đường bay d qua A(1;2;0), VTCP v=(2;-1;2) => x=1+2t, y=2-t, z=2t. Vậy a) ĐÚNG.",
    },
    {
        "id": 3,
        "spoken": (
            "Sang ý b, đây là cái bẫy đầu tiên! Nhiều bạn hay nhầm góc đường với mặt phẳng "
            "dùng hàm cô sin, nhưng phải dùng hàm sin. Tính ra sin an pha bằng hai phần ba, "
            "xấp xỉ không phẩy sáu sáu bảy, nhỏ hơn căn hai trên hai của góc bốn mươi lăm độ. "
            "Góc nâng thực tế chỉ khoảng bốn mươi mốt phẩy tám độ thôi. Ý b hoàn toàn Sai!"
        ),
        "caption": "Ý b: sin(alpha) = 2/3 < sqrt(2)/2 => alpha ≈ 41,8° < 45°. Vậy b) SAI.",
    },
    {
        "id": 4,
        "spoken": (
            "Tiếp theo là ý c. Khoảng cách từ drone đến trạm Mờ ngắn nhất chính là đoạn vuông góc Mờ Hát. "
            "Giải điều kiện tích vô hướng bằng không, ta tìm được ngay t bằng hai giây, "
            "cho ra hình chiếu Hát năm, không, bốn. Tính độ dài Mờ Hát bằng đúng ba mét. Vậy ý c là Đúng!"
        ),
        "caption": "Ý c: MH vuông góc v <=> 9t - 18 = 0 <=> t = 2 => H(5;0;4), MH = 3m. Vậy c) ĐÚNG.",
    },
    {
        "id": 5,
        "spoken": (
            "Và đây là cái bẫy thứ hai ở ý d! Cắt phẳng mặt cầu qua trạm Mờ, ta thấy ngay "
            "tam giác vuông có cạnh huyền năm mét, cạnh góc vuông ba mét, nên cả đoạn dây cung dài tám mét. "
            "Nhiều bạn quên mất tốc độ bay của drone là độ dài vectơ v bằng ba mét trên giây. "
            "Lấy tám chia ba ta được tám phần ba, tức hai phẩy sáu bảy giây, chứ không phải hai giây. Ý d Sai nhé!"
        ),
        "caption": "Ý d: Dây cung L = 2*sqrt(5²-3²) = 8m. Tốc độ |v| = 3 m/s => Δt = 8/3 ≈ 2,67s ≠ 2s. Vậy d) SAI.",
    },
    {
        "id": 6,
        "spoken": (
            "Tóm lại, đáp án chuẩn là a Đúng, b Sai, c Đúng, d Sai. "
            "Hãy nhớ kỹ hai mẹo này để không sập bẫy khi thi tốt nghiệp nhé!"
        ),
        "caption": "Chốt đáp án: a) ĐÚNG | b) SAI | c) ĐÚNG | d) SAI. Nhớ 2 mẹo tránh bẫy!",
    },
]


# ==============================================================================
# 4. SCENE CHINH (CHUAN NET DUT - NET LIEN & MANIM-SLIDES)
# ==============================================================================
class OxyzDroneClimax(Slide):
    def setup(self):
        super().setup()
        self.camera.background_color = ManimColor(BG_CREAM)
        Tex.set_default(tex_template=VI_TEX)
        MathTex.set_default(tex_template=VI_TEX)
        self.srt_logs = []

    def play_beat(self, idx: int, anim_fn):
        """Thu am truoc, phat am thanh, chay hoat anh va bu thoi gian cho khop."""
        item = SCRIPT[idx - 1]
        audio_path, dur = create_voiceover(item["spoken"], idx)
        t_start = float(self.renderer.time)
        self.add_sound(audio_path)

        anim_fn(dur)

        elapsed = float(self.renderer.time) - t_start
        rem = dur + 0.35 - elapsed
        if rem > 0.05:
            self.wait(rem)

        t_end = float(self.renderer.time)
        self.srt_logs.append({"start": t_start, "end": t_end, "caption": item["caption"]})
        self.next_slide()

    def construct(self):
        # Tieu de chung tren cung
        header = vi(r"\textbf{BÀI TOÁN THỰC TẾ OXYZ: DRONE \& TRẠM PHÁT SÓNG}", size=30, color=INK_DARK)
        header.to_edge(UP, buff=0.32)
        header_line = Line(LEFT * 6.4, RIGHT * 6.4, color=C_GRAY, stroke_width=1.5).next_to(header, DOWN, buff=0.14)
        self.add(header, header_line)

        # ----------------------------------------------------------------------
        # CANH 1: HOOK & MO HINH HINH HOC CHUAN NET DUT - NET LIEN
        # ----------------------------------------------------------------------
        hook_badge = vi(r"\textbf{2 CÁI BẪY KINH ĐIỂN TRONG CÂU ĐÚNG/SAI!}", size=30, color=C_RED)
        hook_badge.next_to(header_line, DOWN, buff=0.30)
        hook_box = SurroundingRectangle(hook_badge, color=C_RED, buff=0.16, corner_radius=0.12)

        # Mat dat (Oxy)
        ground = Polygon(
            [-5.9, -2.55, 0], [-0.4, -2.55, 0], [0.7, -1.35, 0], [-4.8, -1.35, 0],
            fill_color="#E2E8F0", fill_opacity=0.85, stroke_color=C_GRAY, stroke_width=1.6,
        )
        ground_lbl = vi(r"Mặt đất $(Oxy)$", size=22, color=C_GRAY).move_to([-1.25, -2.2, 0])

        # Tinh toa do hinh hoc chinh xac theo ty le 3 : 4 : 5
        d_start = np.array([-5.0, -2.0, 0.0])  # Diem A
        u_dir = np.array([2.0, 1.0, 0.0]) / np.sqrt(5.0)
        u_perp = np.array([-1.0, 2.0, 0.0]) / np.sqrt(5.0)

        d_end = d_start + u_dir * 5.4
        pt_H_pos = d_start + u_dir * 3.0       # H nam tren d
        R_vis = 1.55                           # Ban kinh mat cau (R = 5)
        d_MH_vis = R_vis * (3.0 / 5.0)         # MH = 0.93 (ty le 3/5)
        half_chord = R_vis * (4.0 / 5.0)       # Nua day cung = 1.24 (ty le 4/5)

        pt_M_pos = pt_H_pos + u_perp * d_MH_vis
        pt_I1 = pt_H_pos - u_dir * half_chord  # Giao diem vao mat cau
        pt_I2 = pt_H_pos + u_dir * half_chord  # Giao diem ra mat cau

        # Mat cau (S) co xich dao 3D (nua truoc net lien, nua sau net dut)
        sphere_outer = Circle(
            radius=R_vis, color=C_GOLD, fill_color=C_GOLD, fill_opacity=0.10, stroke_width=2.5
        ).move_to(pt_M_pos)
        eq_front = (
            Arc(radius=R_vis, start_angle=PI, angle=PI, color=C_GOLD, stroke_width=1.8, arc_center=ORIGIN)
            .stretch(0.32, dim=1, about_point=ORIGIN)
            .shift(pt_M_pos)
        )
        eq_back = DashedVMobject(
            Arc(radius=R_vis, start_angle=0, angle=PI, color=C_GOLD, stroke_width=1.5, arc_center=ORIGIN)
            .stretch(0.32, dim=1, about_point=ORIGIN)
            .shift(pt_M_pos),
            num_dashes=14,
        )
        sphere_grp = VGroup(sphere_outer, eq_front, eq_back)

        pt_M = Dot(pt_M_pos, color=C_GOLD, radius=0.09)
        lbl_M = mt(r"M(7;2;3)", size=23, color=C_GOLD).next_to(pt_M, UR, buff=0.10)
        lbl_R = mt(r"R=5\text{ m}", size=22, color=C_GOLD).next_to(sphere_outer, UP, buff=0.08)

        pt_A = Dot(d_start, color=C_BLUE, radius=0.09)
        lbl_A = mt(r"A(1;2;0)", size=23, color=C_BLUE).next_to(pt_A, DOWN, buff=0.14)

        # Duong bay d: ngoai mat cau NET LIEN, trong mat cau NET DUT
        ray_in = Line(d_start, pt_I1, color=C_BLUE, stroke_width=3.5)
        ray_inside = DashedLine(pt_I1, pt_I2, color=C_BLUE, stroke_width=3.2, dash_length=0.14)
        ray_out = Arrow(pt_I2, d_end, buff=0, color=C_BLUE, stroke_width=3.5)
        ray_d_grp = VGroup(ray_in, ray_inside, ray_out)

        dot_I1 = Dot(pt_I1, color=C_BLUE, radius=0.06)
        dot_I2 = Dot(pt_I2, color=C_BLUE, radius=0.06)
        drone = Dot(d_start, color=C_RED, radius=0.11).set_z_index(4)

        info_right = VGroup(
            vi(r"\textbf{Dữ kiện bài toán:}", size=26, color=INK_DARK),
            vi(r"$\bullet$ Xuất phát: $A(1; 2; 0)$", size=24),
            vi(r"$\bullet$ Vận tốc: $\vec{v} = (2; -1; 2)\text{ (m/s)}$", size=24),
            vi(r"$\bullet$ Trạm $M(7; 2; 3)$, bán kính $R = 5\text{ m}$", size=24),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).to_edge(RIGHT, buff=0.55).shift(DOWN * 0.25)
        info_box = SurroundingRectangle(info_right, color=C_GRAY, buff=0.24, corner_radius=0.12)

        def anim_scene_1(_dur):
            self.play(FadeIn(ground), Write(ground_lbl), run_time=0.8)
            self.play(FadeIn(pt_A, lbl_A), FadeIn(pt_M, lbl_M), Create(sphere_grp), Write(lbl_R), run_time=1.3)
            self.play(Create(ray_in), Create(ray_inside), Create(ray_out), FadeIn(dot_I1, dot_I2), run_time=1.2)
            self.play(FadeIn(info_right), Create(info_box), run_time=0.8)
            self.play(
                MoveAlongPath(drone, Line(d_start, d_end)),
                FadeIn(hook_badge, scale=0.9),
                Create(hook_box),
                run_time=2.4,
            )

        self.play_beat(1, anim_scene_1)

        # ----------------------------------------------------------------------
        # CANH 2: Y a) DUONG BAY d -> DUNG
        # ----------------------------------------------------------------------
        self.play(FadeOut(hook_badge, hook_box, info_right, info_box), run_time=0.5)

        a_title = vi(r"\textbf{Ý a) Phương trình đường bay $d$:}", size=28, color=C_BLUE)
        a_step1 = vi(r"Đi qua $A(1; 2; 0)$, VTCP $\vec{v} = (2; -1; 2)$", size=24)
        a_eq = mt(
            r"d: \begin{cases} x = 1 + 2t \\ y = 2 - t \\ z = 2t \end{cases} \quad (t \ge 0)",
            size=30, color=INK_DARK,
        )
        a_verdict = vi(r"\textbf{a) ĐÚNG}", size=34, color=C_GREEN)

        a_group = VGroup(a_title, a_step1, a_eq, a_verdict).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        a_group.to_edge(RIGHT, buff=0.65).shift(DOWN * 0.15)
        a_box = SurroundingRectangle(a_verdict, color=C_GREEN, buff=0.16, corner_radius=0.1)

        def anim_scene_2(_dur):
            self.play(Write(a_title), Indicate(pt_A, color=C_BLUE), run_time=1.0)
            self.play(Write(a_step1), ShowPassingFlash(Line(d_start, d_end, color=C_GOLD), time_width=0.5), run_time=1.5)
            self.play(Write(a_eq), run_time=1.8)
            self.play(FadeIn(a_verdict, scale=1.15), Create(a_box), run_time=0.9)

        self.play_beat(2, anim_scene_2)

        # ----------------------------------------------------------------------
        # CANH 3: Y b) CU LAT BAY 1 - GOC NANG (DARK CLIMAX)
        # ----------------------------------------------------------------------
        curtain = Rectangle(
            width=config.frame_width + 1,
            height=config.frame_height + 1,
            fill_color=BG_DARK,
            fill_opacity=0.95,
            stroke_width=0,
        ).set_z_index(5)

        b_header = vi(r"\textbf{CÚ LẬT BẪY 1 -- Ý b) GÓC NÂNG VỚI MẶT ĐẤT $(Oxy)$}", size=30, color=C_GOLD)
        b_header.to_edge(UP, buff=0.45).set_z_index(10)

        # Hinh minh hoa goc 41.8 do so voi 45 do (co duong giong vuong goc net dut)
        orig = np.array([-5.3, -1.7, 0.0])
        base_end = orig + RIGHT * 4.2
        base_line = Line(orig, base_end, color=INK_LIGHT, stroke_width=3).set_z_index(10)
        line_45 = DashedLine(orig, orig + RIGHT * 3.1 + UP * 3.1, color=C_GRAY, stroke_width=2.5).set_z_index(10)
        lbl_45 = mt(r"45^\circ", size=24, color=C_GRAY).next_to(line_45.get_end(), UP, buff=0.1).set_z_index(10)

        tip_real = orig + RIGHT * 3.2 + UP * 2.86  # arctan(2.86/3.2) ~ 41.8 deg
        foot_real = orig + RIGHT * 3.2
        line_real = Arrow(orig, tip_real, buff=0, color=C_BLUE, stroke_width=4).set_z_index(10)
        drop_line = DashedLine(tip_real, foot_real, color=C_GRAY, stroke_width=2.2).set_z_index(10)
        ra_drop = RightAngle(
            Line(foot_real, tip_real), Line(foot_real, orig), length=0.22, quadrant=(1, 1), color=C_GRAY
        ).set_z_index(10)

        arc_alpha = Angle(base_line, line_real, radius=1.1, color=C_GOLD).set_z_index(10)
        lbl_alpha = mt(r"\alpha \approx 41{,}8^\circ", size=26, color=C_GOLD).next_to(arc_alpha, RIGHT, buff=0.15).set_z_index(10)

        b_formula = mt(
            r"\sin\alpha = \frac{|\vec{v}\cdot\vec{k}|}{|\vec{v}|\cdot|\vec{k}|} = \frac{2}{3} \approx 0{,}667",
            size=30, color=INK_LIGHT,
        ).set_z_index(10)
        b_cmp = mt(r"\frac{2}{3} < \frac{\sqrt{2}}{2} = \sin 45^\circ \Rightarrow \alpha < 45^\circ", size=28, color=C_GOLD).set_z_index(10)
        b_trap = vi(r"Nhận định đề bài: $\alpha > 45^\circ$", size=26, color=INK_LIGHT).set_z_index(10)
        b_verdict = vi(r"\textbf{b) SAI}", size=42, color=C_RED).set_z_index(10)

        b_right = VGroup(b_formula, b_cmp, b_trap, b_verdict).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        b_right.to_edge(RIGHT, buff=0.65).shift(DOWN * 0.2).set_z_index(10)
        b_slash = Line(b_trap.get_left(), b_trap.get_right(), color=C_RED, stroke_width=5).set_z_index(12)

        def anim_scene_3(_dur):
            self.play(FadeIn(curtain), Write(b_header), run_time=0.9)
            self.play(Create(base_line), Create(line_45), Write(lbl_45), run_time=1.0)
            self.play(Create(line_real), Create(drop_line), Create(ra_drop), Create(arc_alpha), Write(lbl_alpha), run_time=1.5)
            self.play(Write(b_formula), run_time=1.6)
            self.play(Write(b_cmp), run_time=1.5)
            self.play(FadeIn(b_trap), run_time=0.7)
            self.play(Create(b_slash), Flash(b_verdict, color=C_RED), FadeIn(b_verdict, scale=1.2), run_time=1.2)

        self.play_beat(3, anim_scene_3)

        # ----------------------------------------------------------------------
        # CANH 4: Y c) KHOANG CACH NGAN NHAT MH (NET DUT TRONG CAU + GOC VUONG)
        # ----------------------------------------------------------------------
        b_all = VGroup(
            curtain, b_header, base_line, line_45, lbl_45,
            line_real, drop_line, ra_drop, arc_alpha, lbl_alpha, b_right, b_slash,
        )
        self.play(FadeOut(b_all), FadeOut(a_group, a_box), run_time=0.6)

        pt_H = Dot(pt_H_pos, color=C_GREEN, radius=0.09).set_z_index(4)
        lbl_H = mt(r"H(5;0;4)", size=23, color=C_GREEN).next_to(pt_H, DOWN, buff=0.16)
        # MH nam trong long mat cau -> ve NET DUT
        seg_MH = DashedLine(pt_M_pos, pt_H_pos, color=C_GREEN, stroke_width=3.6, dash_length=0.12)
        ra_MH = RightAngle(
            Line(pt_H_pos, pt_M_pos), Line(pt_H_pos, d_end), length=0.22, quadrant=(1, 1), color=C_GREEN
        )
        lbl_MH = mt(r"MH = 3\text{ m}", size=23, color=C_GREEN).next_to(seg_MH.get_center(), LEFT, buff=0.14)

        c_title = vi(r"\textbf{Ý c) Khoảng cách ngắn nhất $d(M, d)$:}", size=28, color=C_BLUE)
        c_step1 = mt(r"\overrightarrow{MH} \perp \vec{v} \Leftrightarrow 9t - 18 = 0 \Leftrightarrow t = 2", size=28)
        c_step2 = mt(r"\Rightarrow H(5; 0; 4), \quad \overrightarrow{MH} = (-2; -2; 1)", size=28)
        c_step3 = mt(r"d_{\min} = MH = \sqrt{(-2)^2 + (-2)^2 + 1^2} = 3\text{ m}", size=28, color=C_GREEN)
        c_verdict = vi(r"\textbf{c) ĐÚNG}", size=34, color=C_GREEN)

        c_group = VGroup(c_title, c_step1, c_step2, c_step3, c_verdict).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        c_group.to_edge(RIGHT, buff=0.55).shift(DOWN * 0.15)
        c_box = SurroundingRectangle(c_verdict, color=C_GREEN, buff=0.15, corner_radius=0.1)

        def anim_scene_4(_dur):
            self.play(
                drone.animate.move_to(pt_H_pos),
                FadeIn(pt_H, lbl_H),
                Create(seg_MH),
                Create(ra_MH),
                run_time=1.5,
            )
            self.play(Write(lbl_MH), Write(c_title), run_time=1.0)
            self.play(Write(c_step1), run_time=1.6)
            self.play(Write(c_step2), run_time=1.5)
            self.play(Write(c_step3), run_time=1.5)
            self.play(FadeIn(c_verdict, scale=1.15), Create(c_box), run_time=0.9)

        self.play_beat(4, anim_scene_4)

        # ----------------------------------------------------------------------
        # CANH 5: Y d) CU LAT BAY 2 - MAT CAT 2D BLUEPRINT (DARK CLIMAX)
        # ----------------------------------------------------------------------
        d_curtain = curtain.copy()
        d_header = vi(r"\textbf{CÚ LẬT BẪY 2 -- Ý d) THỜI GIAN TRONG VÙNG PHỦ SÓNG}", size=30, color=C_GOLD)
        d_header.to_edge(UP, buff=0.45).set_z_index(10)

        center_2d = np.array([-3.6, -0.25, 0.0])
        circ_2d = Circle(radius=2.1, color=C_GOLD, stroke_width=3.5).move_to(center_2d).set_z_index(10)
        dot_M2 = Dot(center_2d, color=C_GOLD, radius=0.08).set_z_index(11)
        lbl_M2 = mt("M", size=26, color=C_GOLD).next_to(dot_M2, UP, buff=0.1).set_z_index(11)

        h_pt = center_2d + DOWN * 1.26   # 3/5 * 2.1
        half_w = 1.68                    # 4/5 * 2.1
        p_left = h_pt + LEFT * half_w
        p_right = h_pt + RIGHT * half_w

        chord = Line(p_left, p_right, color=C_RED, stroke_width=5).set_z_index(11)
        seg_h2 = DashedLine(center_2d, h_pt, color=C_GREEN, stroke_width=3.5, dash_length=0.12).set_z_index(11)
        ra_h2 = RightAngle(
            Line(h_pt, center_2d), Line(h_pt, p_right), length=0.24, quadrant=(1, 1), color=C_GREEN
        ).set_z_index(11)
        seg_r2 = Line(center_2d, p_right, color=C_GOLD, stroke_width=3.5).set_z_index(11)
        tri_fill = Polygon(center_2d, h_pt, p_right, fill_color=C_BLUE, fill_opacity=0.25, stroke_width=0).set_z_index(10)

        lbl_3 = mt("3", size=26, color=C_GREEN).next_to(seg_h2, LEFT, buff=0.12).set_z_index(12)
        lbl_5 = mt("R=5", size=24, color=C_GOLD).next_to(seg_r2.get_center(), UR, buff=0.08).set_z_index(12)
        lbl_4 = mt("4", size=26, color=C_RED).next_to(Line(h_pt, p_right), DOWN, buff=0.1).set_z_index(12)
        lbl_L = mt(r"L = 8\text{ m}", size=28, color=C_RED).next_to(chord, DOWN, buff=0.45).set_z_index(12)

        d_step1 = mt(r"L = 2\sqrt{R^2 - MH^2} = 2\sqrt{5^2 - 3^2} = 8\text{ m}", size=28, color=INK_LIGHT).set_z_index(10)
        d_step2 = mt(r"|\vec{v}| = \sqrt{2^2 + (-1)^2 + 2^2} = 3\text{ m/s}", size=28, color=C_GOLD).set_z_index(10)
        d_step3 = mt(r"\Delta t = \frac{L}{|\vec{v}|} = \frac{8}{3} \approx 2{,}67\text{ giây}", size=32, color=C_GOLD).set_z_index(10)
        d_trap = vi(r"Đề bài cho: $\Delta t = 2\text{ giây}$", size=26, color=INK_LIGHT).set_z_index(10)
        d_verdict = vi(r"\textbf{d) SAI}", size=42, color=C_RED).set_z_index(10)

        d_right = VGroup(d_step1, d_step2, d_step3, d_trap, d_verdict).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        d_right.to_edge(RIGHT, buff=0.55).shift(DOWN * 0.25).set_z_index(10)
        d_slash = Line(d_trap.get_left(), d_trap.get_right(), color=C_RED, stroke_width=5).set_z_index(12)

        def anim_scene_5(_dur):
            self.play(FadeIn(d_curtain), Write(d_header), run_time=0.9)
            self.play(Create(circ_2d), FadeIn(dot_M2, lbl_M2), run_time=1.0)
            self.play(Create(seg_h2), Create(ra_h2), Create(seg_r2), Create(chord), FadeIn(tri_fill), run_time=1.5)
            self.play(Write(lbl_3), Write(lbl_5), Write(lbl_4), Write(lbl_L), run_time=1.3)
            self.play(Write(d_step1), run_time=1.6)
            self.play(Write(d_step2), run_time=1.5)
            self.play(Write(d_step3), run_time=1.6)
            self.play(FadeIn(d_trap), run_time=0.6)
            self.play(Create(d_slash), Flash(d_verdict, color=C_RED), FadeIn(d_verdict, scale=1.2), run_time=1.2)

        self.play_beat(5, anim_scene_5)

        # ----------------------------------------------------------------------
        # CANH 6: TONG KET & MEO TRANH BAY
        # ----------------------------------------------------------------------
        self.play(*[FadeOut(m) for m in self.mobjects if m not in (header, header_line)], run_time=0.6)

        sum_title = vi(r"\textbf{CHỐT ĐÁP ÁN CHUẨN}", size=36, color=C_BLUE)
        ans_row = VGroup(
            vi(r"\textbf{a) ĐÚNG}", size=34, color=C_GREEN),
            vi(r"\textbf{b) SAI}", size=34, color=C_RED),
            vi(r"\textbf{c) ĐÚNG}", size=34, color=C_GREEN),
            vi(r"\textbf{d) SAI}", size=34, color=C_RED),
        ).arrange(RIGHT, buff=0.75)

        tips = VGroup(
            vi(r"\textbf{2 MẸO TRÁNH BẪY THI TN THPT:}", size=28, color=C_GOLD),
            vi(r"1. Góc giữa đường thẳng và mặt phẳng: luôn dùng hàm $\sin\alpha$.", size=26),
            vi(r"2. Thời gian bay trong vùng phủ sóng: $\Delta t = \dfrac{\text{Độ dài dây cung } L}{|\vec{v}|}$.", size=26),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)

        final_grp = VGroup(sum_title, ans_row, tips).arrange(DOWN, buff=0.55).shift(DOWN * 0.25)
        tips_box = SurroundingRectangle(tips, color=C_GOLD, buff=0.25, corner_radius=0.12)

        def anim_scene_6(_dur):
            self.play(Write(sum_title), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(a, scale=1.1) for a in ans_row], lag_ratio=0.15), run_time=1.5)
            self.play(FadeIn(tips), Create(tips_box), run_time=1.5)

        self.play_beat(6, anim_scene_6)

        # Xuat file phu de SRT tu dong
        export_srt(self.srt_logs, "captions.srt")