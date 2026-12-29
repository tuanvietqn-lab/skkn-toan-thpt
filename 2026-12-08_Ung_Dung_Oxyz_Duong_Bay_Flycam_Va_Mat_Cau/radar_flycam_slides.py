from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import List, Tuple

import numpy as np
from gtts import gTTS
from manim import *
from manim_slides import Slide
from mutagen.mp3 import MP3

# ==============================================================================
# 1. HỆ MÀU & CẤU HÌNH AUDIO-FIRST
# ==============================================================================
BG_CREAM = "#F6F2E9"
BG_DARK = "#0B1324"
INK_DARK = "#0F172A"
INK_LIGHT = "#F8FAFC"
ACCENT_RED = "#DC2626"
ACCENT_GOLD = "#F59E0B"
ACCENT_BLUE = "#2563EB"
ACCENT_GREEN = "#16A34A"

USE_GTTS_ONLY = True  # Mặc định True để tránh treo WebSocket 1006
AUDIO_DIR = Path("tts_audio")
SLIDES_LOG_PATH = Path("scene_timings.json")
SRT_PATH = Path("captions.srt")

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


def vi_tex(text: str, font_size: int = 28, color: str = INK_DARK) -> Tex:
    safe = text.replace("&", r"\&").replace("%", r"\%")
    return Tex(safe, tex_template=VI_TEX, font_size=font_size, color=color)


def format_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000.0))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, millis = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{millis:03d}"


def build_voiceover(spoken: str, index: int) -> Tuple[str, float]:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    mp3_path = AUDIO_DIR / f"scene_{index:02d}.mp3"

    if not mp3_path.exists():
        if not USE_GTTS_ONLY:
            try:
                import asyncio
                import edge_tts

                async def _synth() -> None:
                    comm = edge_tts.Communicate(spoken, "vi-VN-NamMinhNeural")
                    await comm.save(str(mp3_path))

                asyncio.run(_synth())
            except Exception:
                gTTS(text=spoken, lang="vi", slow=False).save(str(mp3_path))
        else:
            gTTS(text=spoken, lang="vi", slow=False).save(str(mp3_path))

    duration = float(MP3(str(mp3_path)).info.length)
    return str(mp3_path), duration


def write_srt(entries: List[Tuple[float, float, str]]) -> None:
    lines: List[str] = []
    for idx, (start, end, caption) in enumerate(entries, start=1):
        clean_cap = re.sub(r"\s+", " ", caption).strip()
        lines.append(str(idx))
        lines.append(f"{format_srt_time(start)} --> {format_srt_time(end)}")
        lines.append(clean_cap)
        lines.append("")
    SRT_PATH.write_text("\n".join(lines), encoding="utf-8")


# ==============================================================================
# 2. HÌNH HỌC 3D CHIẾU ĐỒNG ĐO (KHỚP XÍCH ĐẠO & NÉT ĐỨT/LIỀN)
# ==============================================================================
def iso_proj(pt: np.ndarray, scale: float = 0.24, origin: np.ndarray = ORIGIN) -> np.ndarray:
    x, y, z = float(pt[0]), float(pt[1]), float(pt[2])
    # Chiếu đẳng đo nhẹ để giữ tỉ lệ trực quan
    u = (x - 0.55 * y) * scale
    v = (z + 0.35 * y - 0.22 * x) * scale
    return origin + np.array([u, v, 0.0])


def make_3d_ellipse_arc(
    center_3d: np.ndarray,
    radius_3d: float,
    start_angle: float,
    angle_span: float,
    scale: float,
    origin: np.ndarray,
    color: str,
    stroke_width: float = 2.6,
    dashed: bool = False,
) -> VMobject:
    center_2d = iso_proj(center_3d, scale=scale, origin=origin)
    arc = Arc(
        radius=radius_3d * scale,
        start_angle=start_angle,
        angle=angle_span,
        arc_center=ORIGIN,
        color=color,
        stroke_width=stroke_width,
    )
    # Khớp xích đạo mặt cầu theo trục tung bằng stretch quanh ORIGIN rồi mới shift
    arc.stretch(0.42, dim=1, about_point=ORIGIN)
    arc.shift(center_2d)
    if dashed:
        return DashedVMobject(arc, num_dashes=16)
    return arc


# ==============================================================================
# 3. SCENE CHÍNH (MANIM-SLIDES)
# ==============================================================================
class RadarFlycamScene(Slide):
    def setup(self) -> None:
        super().setup()
        self.camera.background_color = ManimColor(BG_CREAM)
        self._cursor_t = 0.0
        self._timings: List[dict] = []
        self._srt_entries: List[Tuple[float, float, str]] = []

    def play_scene_audio(self, scene_id: int, spoken: str, caption: str, min_hold: float = 1.5) -> float:
        mp3_path, audio_dur = build_voiceover(spoken, scene_id)
        start_t = self._cursor_t
        self.add_sound(mp3_path)
        total_dur = max(audio_dur + 0.6, min_hold)
        self.wait(total_dur)
        end_t = start_t + total_dur
        self._cursor_t = end_t
        self._srt_entries.append((start_t, end_t, caption))
        self._timings.append(
            {
                "scene": scene_id,
                "start": round(start_t, 3),
                "end": round(end_t, 3),
                "duration": round(total_dur, 3),
                "audio_file": os.path.basename(mp3_path),
            }
        )
        return total_dur

    def construct(self) -> None:
        # Tọa độ bài toán (đơn vị km)
        I = np.array([1.0, 3.0, 5.0])
        R = 5.0
        v = np.array([1.0, 2.0, 2.0])  # |v| = 3
        t_H = 2.0
        H = np.array([1.0, -3.0, 2.0]) + t_H * v  # (3, 1, 6)
        t_M, t_N = 2.0 / 3.0, 10.0 / 3.0
        M = np.array([1.0, -3.0, 2.0]) + t_M * v
        N = np.array([1.0, -3.0, 2.0]) + t_N * v

        # Khung mô phỏng bên phải
        sim_origin = np.array([3.3, -0.35, 0.0])
        sim_scale = 0.23

        sphere_outer = Circle(radius=R * sim_scale, color=ACCENT_BLUE, stroke_width=3.0).move_to(
            iso_proj(I, sim_scale, sim_origin)
        )
        eq_back = make_3d_ellipse_arc(I, R, 0, PI, sim_scale, sim_origin, ACCENT_BLUE, 2.0, dashed=True)
        eq_front = make_3d_ellipse_arc(I, R, PI, PI, sim_scale, sim_origin, ACCENT_BLUE, 3.2, dashed=False)

        pt_I = Dot(iso_proj(I, sim_scale, sim_origin), color=ACCENT_BLUE, radius=0.07)
        lbl_I = vi_tex("I(1;3;5)", 22, ACCENT_BLUE).next_to(pt_I, LEFT, buff=0.14)

        # Đường bay: ngoài cầu nét liền, trong cầu (MN) nét xanh lá đậm
        p_ext_1 = iso_proj(np.array([1.0, -3.0, 2.0]), sim_scale, sim_origin)
        p_M = iso_proj(M, sim_scale, sim_origin)
        p_N = iso_proj(N, sim_scale, sim_origin)
        p_ext_2 = iso_proj(np.array([1.0, -3.0, 2.0]) + 4.4 * v, sim_scale, sim_origin)

        seg_out_1 = Line(p_ext_1, p_M, color=INK_DARK, stroke_width=2.6)
        seg_in_MN = Line(p_M, p_N, color=ACCENT_GREEN, stroke_width=5.5)
        seg_out_2 = DashedLine(p_N, p_ext_2, color=INK_DARK, stroke_width=2.4)

        pt_H = Dot(iso_proj(H, sim_scale, sim_origin), color=ACCENT_GOLD, radius=0.08)
        lbl_H = vi_tex("H(3;1;6)", 22, ACCENT_GOLD).next_to(pt_H, UP + RIGHT, buff=0.12)
        seg_IH = DashedLine(iso_proj(I, sim_scale, sim_origin), iso_proj(H, sim_scale, sim_origin), color=ACCENT_RED, stroke_width=3.0)

        # ----------------------------------------------------------------------
        # CẢNH 1: HOOK & MẶT CẦU (S)
        # ----------------------------------------------------------------------
        title = vi_tex("Bài toán Radar \\& Flycam (Oxyz)", 38, INK_DARK).to_edge(UP, buff=0.35)
        card_1 = VGroup(
            vi_tex("Vùng phủ sóng mặt cầu (S):", 28, INK_DARK),
            MathTex(r"(x-1)^2 + (y-3)^2 + (z-5)^2 = 25", color=ACCENT_BLUE).scale(0.95),
            vi_tex("Tâm I(1;3;5), bán kính R = 5 km", 25, INK_DARK),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).shift(LEFT * 2.8 + UP * 0.4)
        box_1 = SurroundingRectangle(card_1, color=ACCENT_BLUE, buff=0.25, corner_radius=0.12)

        self.play(FadeIn(title), Create(sphere_outer), Create(eq_back), Create(eq_front), FadeIn(pt_I, lbl_I))
        self.play(FadeIn(card_1), Create(box_1))
        self.play_scene_audio(
            1,
            "Chào các em. Một trạm radar phủ sóng hình cầu tâm I một, ba, năm, bán kính năm ki-lô-mét. Nhìn nhanh, phương trình mặt cầu là gì?",
            r"$(S): (x-1)^2 + (y-3)^2 + (z-5)^2 = 25,\; R = 5\text{ km}$",
        )
        self.next_slide()

        # ----------------------------------------------------------------------
        # CẢNH 2: QUỸ ĐẠO & TỐC ĐỘ
        # ----------------------------------------------------------------------
        card_2 = VGroup(
            vi_tex("Vectơ vận tốc:", 28, INK_DARK),
            MathTex(r"\vec{v} = (1;2;2) \Rightarrow v = \sqrt{1^2+2^2+2^2} = 3\text{ km/phút}", color=INK_DARK).scale(0.88),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).next_to(box_1, DOWN, aligned_edge=LEFT, buff=0.35)
        box_2 = SurroundingRectangle(card_2, color=ACCENT_GREEN, buff=0.22, corner_radius=0.12)

        self.play(Create(seg_out_1), Create(seg_in_MN), Create(seg_out_2))
        self.play(FadeIn(card_2), Create(box_2))
        self.play_scene_audio(
            2,
            "Fly-cam bay thẳng đều với vectơ vận tốc một, hai, hai. Tốc độ bay là căn của tổng bình phương, bằng ba ki-lô-mét trên phút.",
            r"$\vec{v} = (1;2;2) \Rightarrow v = 3\text{ km/phút}$",
        )
        self.next_slide()

        # ----------------------------------------------------------------------
        # CẢNH 3: CAO TRÀO LẬT BẪY (NỀN TỐI #0B1324)
        # ----------------------------------------------------------------------
        curtain = Rectangle(width=16, height=9, fill_color=BG_DARK, fill_opacity=0.95, stroke_width=0)
        trap_1 = MathTex(r"\text{Bẫy 1: } t = 0 \text{ (sai)}", color=ACCENT_RED).scale(0.95)
        trap_2 = MathTex(r"\text{Bẫy 2: } MN = 2R = 10\text{ km (sai)}", color=ACCENT_RED).scale(0.95)
        cross_1 = Cross(trap_1, stroke_color=ACCENT_RED, stroke_width=5)
        cross_2 = Cross(trap_2, stroke_color=ACCENT_RED, stroke_width=5)

        truth_block = VGroup(
            MathTex(r"\overrightarrow{IH}\cdot\vec{v} = 0 \iff 9t - 18 = 0 \Rightarrow t = 2\text{ phút}", color=ACCENT_GOLD).scale(0.95),
            MathTex(r"H(3;1;6),\quad IH = \sqrt{2^2 + (-2)^2 + 1^2} = 3\text{ km}", color=INK_LIGHT).scale(0.95),
        ).arrange(DOWN, buff=0.28)

        traps_group = VGroup(
            VGroup(trap_1, cross_1),
            VGroup(trap_2, cross_2),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)

        climax_content = VGroup(traps_group, truth_block).arrange(DOWN, buff=0.55).move_to(ORIGIN)

        self.play(FadeIn(curtain))
        self.play(LaggedStart(*[FadeIn(m) for m in traps_group], lag_ratio=0.2))
        self.play(FadeIn(truth_block))
        self.play_scene_audio(
            3,
            "Dừng lại ở bẫy hay gặp: nhiều bạn tưởng gần nhất là ở tê bằng không, hoặc nhầm dây cung bằng hai lần bán kính. Thực tế, tích vô hướng bằng không cho tê bằng hai, điểm H là ba, một, sáu, và I H bằng ba.",
            r"Bẫy: $t\neq 0, MN\neq 2R$. $\overrightarrow{IH}\cdot\vec{v}=0 \Rightarrow t=2,\; H(3;1;6),\; IH=3$",
        )
        self.next_slide()

        # ----------------------------------------------------------------------
        # CẢNH 4: CHỐT ĐÁP ÁN (TRỞ VỀ NỀN KEM)
        # ----------------------------------------------------------------------
        self.play(FadeOut(curtain), FadeOut(climax_content))
        self.play(Create(seg_IH), FadeIn(pt_H, lbl_H))

        summary = VGroup(
            vi_tex("Tam giác vuông IHM:", 30, INK_DARK),
            MathTex(r"HM = \sqrt{R^2 - IH^2} = \sqrt{25 - 9} = 4\text{ km}", color=INK_DARK).scale(0.95),
            MathTex(r"MN = 2HM = 8\text{ km}", color=ACCENT_GREEN).scale(1.05),
            MathTex(r"\Delta t = \frac{MN}{v} = \frac{8}{3}\text{ phút} \approx 2{,}67\text{ phút}", color=ACCENT_BLUE).scale(1.0),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).shift(LEFT * 2.7 + DOWN * 0.2)
        box_4 = SurroundingRectangle(summary, color=ACCENT_GOLD, buff=0.28, corner_radius=0.14)

        self.play(FadeIn(summary), Create(box_4))
        self.play_scene_audio(
            4,
            "Trong tam giác vuông I H M, cạnh H M bằng bốn nên dây cung M N bằng tám ki-lô-mét. Chia cho tốc độ ba, thời gian trong vùng phủ là tám phần ba phút.",
            r"$HM = \sqrt{5^2-3^2} = 4 \Rightarrow MN = 8\text{ km},\; \Delta t = \frac{8}{3}\text{ phút}$",
        )

        # Lưu log mốc thời gian & phụ đề SRT
        SLIDES_LOG_PATH.write_text(json.dumps(self._timings, ensure_ascii=False, indent=2), encoding="utf-8")
        write_srt(self._srt_entries)
        self.next_slide()