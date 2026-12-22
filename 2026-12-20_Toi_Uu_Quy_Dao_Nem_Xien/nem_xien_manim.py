import os
import asyncio
import numpy as np
import edge_tts
from mutagen.mp3 import MP3
from manim import *

# Cấu hình giọng đọc tiếng Việt
# Đổi sang "vi-VN-HoaiMyNeural" nếu bạn muốn dùng giọng nữ
VOICE = "vi-VN-NamMinhNeural"
AUDIO_DIR = "tts_audio"
os.makedirs(AUDIO_DIR, exist_ok=True)


import time

def create_voiceover(text: str, index: int) -> tuple[str, float]:
    """Tạo file âm thanh mp3 có cơ chế cache và tự thử lại khi rớt mạng."""
    filepath = os.path.join(AUDIO_DIR, f"scene_{index}.mp3")

    # Nếu file âm thanh này đã tạo thành công trước đó rồi thì dùng lại luôn
    if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
        return filepath, MP3(filepath).info.length

    async def _generate():
        communicate = edge_tts.Communicate(text, VOICE, rate="+5%")
        await communicate.save(filepath)

    # Thử tối đa 5 lần nếu gặp lỗi kết nối
    for attempt in range(5):
        try:
            asyncio.run(_generate())
            if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                return filepath, MP3(filepath).info.length
        except Exception as e:
            print(f"[Cảnh báo] Lỗi TTS ở scene {index} (lần {attempt + 1}/5): {e}")
            time.sleep(3)

    raise RuntimeError(f"Không thể tạo âm thanh cho scene {index} sau 5 lần thử.")
    """Tạo file âm thanh mp3 từ văn bản và trả về (đường dẫn, thời lượng giây)."""
    filepath = os.path.join(AUDIO_DIR, f"scene_{index}.mp3")

    async def _generate():
        communicate = edge_tts.Communicate(text, VOICE, rate="+5%")
        await communicate.save(filepath)

    asyncio.run(_generate())
    duration = MP3(filepath).info.length
    return filepath, duration


class BaiToanNemXien(Scene):
    def construct(self):
        # Tham số vật lý của bài toán
        v0 = 9.0
        g = 9.8
        alpha_deg = 55.0  # Góc minh họa cho phần phân tích (khác 45 độ)
        alpha = np.deg2rad(alpha_deg)

        def traj_func(x, angle_rad):
            return (-g / (2 * v0**2 * np.cos(angle_rad) ** 2)) * (x**2) + x * np.tan(angle_rad)

        # =====================================================================
        # TIÊU ĐỀ CHUNG
        # =====================================================================
        title = Text(
            "BÀI TOÁN CHUYỂN ĐỘNG NÉM XIÊN",
            font="Arial",
            font_size=30,
            weight=BOLD,
            color=YELLOW,
        ).to_edge(UP, buff=0.25)

        # Hệ trục tọa độ bên trái (giới hạn x_length=5.3 để không tràn viền)
        axes = Axes(
            x_range=[0, 9.5, 1],
            y_range=[0, 4.5, 1],
            x_length=5.3,
            y_length=4.2,
            axis_config={"include_tip": True, "font_size": 20},
            x_axis_config={"numbers_to_include": [2, 4, 6, 8]},
            y_axis_config={"numbers_to_include": [1, 2, 3, 4]},
        ).to_edge(LEFT, buff=0.55).shift(DOWN * 0.35)

        x_label = MathTex("x\\text{ (m)}", font_size=24).next_to(axes.x_axis.get_end(), DOWN, buff=0.15)
        y_label = MathTex("y\\text{ (m)}", font_size=24).next_to(axes.y_axis.get_end(), LEFT, buff=0.15)
        axes_group = VGroup(axes, x_label, y_label)

        # =====================================================================
        # PHÂN CẢNH 1: GIỚI THIỆU ĐỀ BÀI & MÔ PHỎNG QUỸ ĐẠO
        # =====================================================================
        text_1 = (
            "Chào các em! Hôm nay chúng ta sẽ cùng giải một bài toán thực tế rất thú vị "
            "về chuyển động ném xiên. Một vật được ném từ mặt đất lên trời với vận tốc ban đầu "
            "vê không bằng 9 mét trên giây, tạo với phương ngang một góc an pha. "
            "Quỹ đạo của vật là một đường parabol có phương trình y bằng trừ gờ trên 2 vê không bình "
            "nhân cos bình an pha, nhân x bình, cộng x nhân tang an pha. "
            "Nhiệm vụ của chúng ta là tìm độ cao lớn nhất, thời điểm đạt độ cao đó, "
            "và tìm góc ném để vật bay xa nhất."
        )
        audio_1, dur_1 = create_voiceover(text_1, 1)
        self.add_sound(audio_1)

        L_demo = (v0**2 * np.sin(2 * alpha)) / g
        curve_demo = axes.plot(lambda x: traj_func(x, alpha), x_range=[0, L_demo], color=BLUE_C, stroke_width=3.5)

        # Vật chuyển động + vector vận tốc ban đầu + cung góc alpha
        ball = Dot(axes.c2p(0, 0), color=YELLOW, radius=0.09)
        v0_vec = Arrow(
            axes.c2p(0, 0),
            axes.c2p(1.8 * np.cos(alpha), 1.8 * np.sin(alpha)),
            buff=0,
            color=RED_C,
            stroke_width=3,
        )
        v0_label = MathTex(r"\vec{v}_0", color=RED_C, font_size=26).next_to(v0_vec.get_end(), UP + RIGHT, buff=0.05)
        arc_alpha = Angle(
            Line(axes.c2p(0, 0), axes.c2p(2, 0)),
            Line(axes.c2p(0, 0), axes.c2p(2 * np.cos(alpha), 2 * np.sin(alpha))),
            radius=0.55,
            color=GREEN_C,
        )
        alpha_lbl = MathTex(r"\alpha", color=GREEN_C, font_size=24).next_to(arc_alpha, RIGHT, buff=0.08).shift(UP * 0.05)

        # Tóm tắt bên phải
        s1_head = Text("Tóm tắt đề bài:", font="Arial", font_size=24, weight=BOLD, color=BLUE_B)
        s1_p1 = VGroup(
            Text("Vận tốc ban đầu:", font="Arial", font_size=21),
            MathTex(r"v_0 = 9\text{ m/s}", font_size=25, color=YELLOW),
        ).arrange(RIGHT, buff=0.15)
        s1_p2 = VGroup(
            Text("Gia tốc trọng trường:", font="Arial", font_size=21),
            MathTex(r"g = 9,8\text{ m/s}^2", font_size=25, color=YELLOW),
        ).arrange(RIGHT, buff=0.15)
        s1_eq_title = Text("Phương trình quỹ đạo:", font="Arial", font_size=21)
        s1_eq = MathTex(
            r"y = \frac{-g}{2v_0^2 \cos^2\alpha}x^2 + x\tan\alpha",
            font_size=28,
            color=BLUE_A,
        )
        right_s1 = VGroup(s1_head, s1_p1, s1_p2, s1_eq_title, s1_eq).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        right_s1.to_edge(RIGHT, buff=0.55).shift(UP * 0.2)

        t_anim = 0.0
        self.play(Write(title), Create(axes_group), run_time=1.8)
        t_anim += 1.8
        self.play(FadeIn(s1_head), FadeIn(s1_p1), FadeIn(s1_p2), run_time=1.5)
        t_anim += 1.5
        self.play(GrowArrow(v0_vec), Write(v0_label), Create(arc_alpha), Write(alpha_lbl), FadeIn(ball), run_time=1.5)
        t_anim += 1.5
        self.play(
            Create(curve_demo),
            MoveAlongPath(ball, curve_demo),
            Write(s1_eq_title),
            Write(s1_eq),
            run_time=2.5,
        )
        t_anim += 2.5
        self.wait(max(0.2, dur_1 - t_anim + 0.3))

        # =====================================================================
        # PHÂN CẢNH 2: CÂU A - TÌM ĐỘ CAO LỚN NHẤT (y_max)
        # =====================================================================
        text_2 = (
            "Đầu tiên, ta giải câu a. Nhìn vào đồ thị, quỹ đạo của vật là một parabol úp ngược "
            "vì hệ số a nhỏ hơn không. Do đó, độ cao lớn nhất của vật chính là tung độ đỉnh y mắc. "
            "Áp dụng công thức đỉnh parabol, ta có hoành độ đỉnh x y bằng trừ b trên 2 a, "
            "rút gọn được vê không bình nhân sin an pha nhân cos an pha trên gờ. "
            "Từ đó, độ cao lớn nhất y mắc bằng trừ b bình trên 4 a, rút gọn thành "
            "vê không bình nhân sin bình an pha chia 2 gờ. Thay vê không bằng 9 và gờ bằng 9 phẩy 8 vào, "
            "ta thu được kết quả y mắc xấp xỉ 4 phẩy 13 nhân sin bình an pha mét."
        )
        audio_2, dur_2 = create_voiceover(text_2, 2)
        self.add_sound(audio_2)

        x_peak = (v0**2 * np.sin(alpha) * np.cos(alpha)) / g
        y_peak = (v0**2 * (np.sin(alpha) ** 2)) / (2 * g)
        peak_pt = axes.c2p(x_peak, y_peak)

        peak_dot = Dot(peak_pt, color=RED, radius=0.09)
        peak_lbl = MathTex("I", color=RED, font_size=26).next_to(peak_dot, UP, buff=0.1)
        dash_x = DashedLine(peak_pt, axes.c2p(x_peak, 0), color=RED_B)
        dash_y = DashedLine(peak_pt, axes.c2p(0, y_peak), color=RED_B)
        x_peak_lbl = MathTex("x_I", color=RED_B, font_size=24).next_to(axes.c2p(x_peak, 0), DOWN, buff=0.12)
        y_peak_lbl = MathTex("y_{\\max}", color=RED_B, font_size=24).next_to(axes.c2p(0, y_peak), LEFT, buff=0.12)

        s2_head = Text("a) Độ cao lớn nhất của vật:", font="Arial", font_size=23, weight=BOLD, color=GREEN_B)
        s2_l1 = VGroup(
            Text("Dạng parabol:", font="Arial", font_size=20),
            MathTex(r"y = Ax^2 + Bx \;\; (A < 0)", font_size=24),
        ).arrange(RIGHT, buff=0.12)
        s2_l2 = MathTex(r"x_I = -\frac{B}{2A} = \frac{v_0^2 \sin\alpha \cos\alpha}{g}", font_size=25)
        s2_l3 = MathTex(r"y_{\max} = -\frac{B^2}{4A} = \frac{v_0^2 \sin^2\alpha}{2g}", font_size=25)
        s2_l4 = MathTex(
            r"y_{\max} = \frac{9^2 \sin^2\alpha}{2 \cdot 9,8} \approx 4,13\sin^2\alpha \text{ (m)}",
            font_size=26,
            color=YELLOW,
        )
        right_s2 = VGroup(s2_head, s2_l1, s2_l2, s2_l3, s2_l4).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        right_s2.to_edge(RIGHT, buff=0.45).shift(UP * 0.1)
        box_ymax = SurroundingRectangle(s2_l4, color=YELLOW, buff=0.1)

        t_anim = 0.0
        self.play(FadeOut(right_s1), FadeOut(ball), run_time=0.8)
        t_anim += 0.8
        self.play(FadeIn(s2_head), FadeIn(s2_l1), FadeIn(peak_dot), Write(peak_lbl), run_time=1.8)
        t_anim += 1.8
        self.play(Create(dash_x), Write(x_peak_lbl), Write(s2_l2), run_time=2.5)
        t_anim += 2.5
        self.play(Create(dash_y), Write(y_peak_lbl), Write(s2_l3), run_time=2.5)
        t_anim += 2.5
        self.play(Write(s2_l4), Create(box_ymax), run_time=2.0)
        t_anim += 2.0
        self.wait(max(0.2, dur_2 - t_anim + 0.3))

        # =====================================================================
        # PHÂN CẢNH 3: CÂU A - THỜI ĐIỂM ĐẠT ĐỘ CAO LỚN NHẤT (t)
        # =====================================================================
        text_3 = (
            "Tiếp theo, để tìm thời điểm vật đạt độ cao lớn nhất, các em nhớ rằng theo phương nằm ngang, "
            "vật chuyển động thẳng đều với vận tốc vê x bằng vê không nhân cos an pha. "
            "Vậy thời gian tê sẽ bằng quãng đường x y chia cho vận tốc vê x. "
            "Rút gọn cos an pha ở tử và mẫu, ta được tê bằng vê không nhân sin an pha chia gờ. "
            "Thay số vào, ta có thời điểm cần tìm là tê xấp xỉ 0 phẩy 92 nhân sin an pha giây."
        )
        audio_3, dur_3 = create_voiceover(text_3, 3)
        self.add_sound(audio_3)

        # Minh họa vận tốc ngang trên trục Ox
        vx_arrow = Arrow(axes.c2p(0, 0), axes.c2p(x_peak, 0), buff=0, color=GREEN, stroke_width=4)
        vx_lbl = MathTex(r"v_x = v_0\cos\alpha", color=GREEN, font_size=22).next_to(vx_arrow, UP, buff=0.1)

        s3_head = Text("Thời điểm đạt độ cao lớn nhất:", font="Arial", font_size=23, weight=BOLD, color=GREEN_B)
        s3_l1 = VGroup(
            Text("Vận tốc phương ngang:", font="Arial", font_size=20),
            MathTex(r"v_x = v_0\cos\alpha", font_size=24, color=GREEN),
        ).arrange(RIGHT, buff=0.12)
        s3_l2 = MathTex(
            r"t = \frac{x_I}{v_x} = \frac{v_0^2 \sin\alpha\cos\alpha}{g \cdot v_0\cos\alpha} = \frac{v_0\sin\alpha}{g}",
            font_size=25,
        )
        s3_l3 = MathTex(
            r"t = \frac{9\sin\alpha}{9,8} \approx 0,92\sin\alpha \text{ (s)}",
            font_size=26,
            color=GREEN_C,
        )
        right_s3 = VGroup(s3_head, s3_l1, s3_l2, s3_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        right_s3.to_edge(RIGHT, buff=0.45).shift(UP * 0.1)
        box_t = SurroundingRectangle(s3_l3, color=GREEN_C, buff=0.1)

        t_anim = 0.0
        self.play(FadeOut(right_s2), FadeOut(box_ymax), run_time=0.8)
        t_anim += 0.8
        self.play(FadeIn(s3_head), FadeIn(s3_l1), GrowArrow(vx_arrow), Write(vx_lbl), run_time=2.0)
        t_anim += 2.0
        self.play(Write(s3_l2), run_time=2.5)
        t_anim += 2.5
        self.play(Write(s3_l3), Create(box_t), run_time=2.0)
        t_anim += 2.0
        self.wait(max(0.2, dur_3 - t_anim + 0.3))

        # =====================================================================
        # PHÂN CẢNH 4: CÂU B - TÌM GÓC NÉM ĐỂ TẦM NÉM XA LỚN NHẤT
        # =====================================================================
        text_4 = (
            "Sang câu b, vật chạm đất khi độ cao y bằng không. Giải phương trình y bằng không "
            "với x lớn hơn không, ta tìm được tầm ném xa lờ bằng 2 vê không bình nhân sin an pha "
            "nhân cos an pha trên gờ. Dùng công thức nhân đôi, ta viết gọn lại thành "
            "vê không bình nhân sin của 2 an pha chia gờ. Vì sin của 2 an pha luôn nhỏ hơn hoặc bằng một, "
            "nên tầm ném xa lờ đạt giá trị lớn nhất khi sin 2 an pha bằng một, tức là 2 an pha bằng 90 độ, "
            "suy ra góc ném an pha bằng 45 độ. Khi đó, vật bay xa nhất được khoảng 8 phẩy 27 mét."
        )
        audio_4, dur_4 = create_voiceover(text_4, 4)
        self.add_sound(audio_4)

        land_dot = Dot(axes.c2p(L_demo, 0), color=ORANGE, radius=0.09)
        range_arrow = DoubleArrow(
            axes.c2p(0, -0.35),
            axes.c2p(L_demo, -0.35),
            buff=0,
            color=ORANGE,
            tip_length=0.18,
            stroke_width=3,
        )
        range_lbl = MathTex(r"L", color=ORANGE, font_size=26).next_to(range_arrow, DOWN, buff=0.08)

        s4_head = Text("b) Góc ném để tầm xa lớn nhất:", font="Arial", font_size=23, weight=BOLD, color=ORANGE)
        s4_l1 = VGroup(
            Text("Vật chạm đất", font="Arial", font_size=20),
            MathTex(r"(y = 0,\, x > 0):", font_size=23),
        ).arrange(RIGHT, buff=0.1)
        s4_l2 = MathTex(r"L = \frac{2v_0^2 \sin\alpha\cos\alpha}{g} = \frac{v_0^2 \sin(2\alpha)}{g}", font_size=25)
        s4_l3 = VGroup(
            Text("Vì", font="Arial", font_size=20),
            MathTex(r"\sin(2\alpha) \le 1", font_size=25, color=BLUE_B),
            Text("nên", font="Arial", font_size=20),
            MathTex(r"L_{\max}", font_size=25, color=ORANGE),
            Text("khi:", font="Arial", font_size=20),
        ).arrange(RIGHT, buff=0.1)
        s4_l4 = MathTex(r"\sin(2\alpha) = 1 \Leftrightarrow 2\alpha = 90^\circ \Leftrightarrow \alpha = 45^\circ", font_size=25, color=YELLOW)
        s4_l5 = MathTex(r"L_{\max} = \frac{9^2}{9,8} \approx 8,27\text{ (m)}", font_size=25, color=ORANGE)

        right_s4 = VGroup(s4_head, s4_l1, s4_l2, s4_l3, s4_l4, s4_l5).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        right_s4.to_edge(RIGHT, buff=0.4).shift(UP * 0.05)
        box_alpha = SurroundingRectangle(s4_l4, color=YELLOW, buff=0.08)

        t_anim = 0.0
        self.play(
            FadeOut(right_s3),
            FadeOut(box_t),
            FadeOut(vx_arrow),
            FadeOut(vx_lbl),
            FadeOut(peak_dot),
            FadeOut(peak_lbl),
            FadeOut(dash_x),
            FadeOut(dash_y),
            FadeOut(x_peak_lbl),
            FadeOut(y_peak_lbl),
            run_time=1.0,
        )
        t_anim += 1.0
        self.play(FadeIn(s4_head), FadeIn(s4_l1), FadeIn(land_dot), GrowArrow(range_arrow), Write(range_lbl), run_time=1.8)
        t_anim += 1.8
        self.play(Write(s4_l2), run_time=2.5)
        t_anim += 2.5
        self.play(FadeIn(s4_l3), Write(s4_l4), Create(box_alpha), run_time=2.5)
        t_anim += 2.5
        self.play(Write(s4_l5), run_time=1.8)
        t_anim += 1.8
        self.wait(max(0.2, dur_4 - t_anim + 0.3))

        # =====================================================================
        # PHÂN CẢNH 5: SO SÁNH CÁC GÓC NÉM & TỔNG KẾT
        # =====================================================================
        text_5 = (
            "Hãy nhìn lên đồ thị so sánh ba góc ném 30 độ, 60 độ và 45 độ. "
            "Rõ ràng đường màu vàng ứng với góc 45 độ cho tầm bay xa nhất. "
            "Như vậy chúng ta đã hoàn thành trọn vẹn bài toán. "
            "Chúc các em học tốt và hẹn gặp lại ở các video tiếp theo!"
        )
        audio_5, dur_5 = create_voiceover(text_5, 5)
        self.add_sound(audio_5)

        a30, a45, a60 = np.deg2rad(30), np.deg2rad(45), np.deg2rad(60)
        L30 = (v0**2 * np.sin(2 * a30)) / g
        L45 = (v0**2 * np.sin(2 * a45)) / g
        L60 = (v0**2 * np.sin(2 * a60)) / g

        c30 = DashedVMobject(axes.plot(lambda x: traj_func(x, a30), x_range=[0, L30], color=GRAY_B, stroke_width=2.5), num_dashes=25)
        c60 = DashedVMobject(axes.plot(lambda x: traj_func(x, a60), x_range=[0, L60], color=GRAY_B, stroke_width=2.5), num_dashes=30)
        c45 = axes.plot(lambda x: traj_func(x, a45), x_range=[0, L45], color=YELLOW, stroke_width=4.0)

        lbl30 = MathTex(r"30^\circ", color=GRAY_B, font_size=22).next_to(axes.c2p(L30 / 2, traj_func(L30 / 2, a30)), DOWN, buff=0.1)
        lbl60 = MathTex(r"60^\circ", color=GRAY_B, font_size=22).next_to(axes.c2p(L60 / 2, traj_func(L60 / 2, a60)), UP, buff=0.1)
        lbl45 = VGroup(MathTex(r"45^\circ", color=YELLOW, font_size=22),Text("(Xa nhất)", font="Arial", color=YELLOW, font_size=18),).arrange(RIGHT, buff=0.06).next_to(
    axes.c2p(L45 / 2, traj_func(L45 / 2, a45)), UP, buff=0.12)

        # Bảng tổng kết bên phải (dùng MathTex \checkmark tránh lỗi ô vuông Unicode)
        sum_head = Text("TỔNG KẾT ĐÁP ÁN", font="Arial", font_size=25, weight=BOLD, color=YELLOW)
        row1 = VGroup(
            MathTex(r"\checkmark", color=GREEN, font_size=28),
            Text("Độ cao cực đại:", font="Arial", font_size=20),
            MathTex(r"y_{\max} \approx 4,13\sin^2\alpha\text{ (m)}", font_size=23, color=WHITE),
        ).arrange(RIGHT, buff=0.12)
        row2 = VGroup(
            MathTex(r"\checkmark", color=GREEN, font_size=28),
            Text("Thời điểm đạt đỉnh:", font="Arial", font_size=20),
            MathTex(r"t \approx 0,92\sin\alpha\text{ (s)}", font_size=23, color=WHITE),
        ).arrange(RIGHT, buff=0.12)
        row3 = VGroup(
            MathTex(r"\checkmark", color=GREEN, font_size=28),
            Text("Tầm xa lớn nhất:", font="Arial", font_size=20),
            MathTex(r"\alpha = 45^\circ \Rightarrow L_{\max} \approx 8,27\text{ m}", font_size=23, color=YELLOW),
        ).arrange(RIGHT, buff=0.12)

        summary_group = VGroup(sum_head, row1, row2, row3).arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        summary_group.to_edge(RIGHT, buff=0.45).shift(UP * 0.15)
        summary_box = SurroundingRectangle(summary_group, color=BLUE_C, buff=0.22, corner_radius=0.15)

        t_anim = 0.0
        self.play(
            FadeOut(right_s4),
            FadeOut(box_alpha),
            FadeOut(curve_demo),
            FadeOut(v0_vec),
            FadeOut(v0_label),
            FadeOut(arc_alpha),
            FadeOut(alpha_lbl),
            FadeOut(land_dot),
            FadeOut(range_arrow),
            FadeOut(range_lbl),
            run_time=1.0,
        )
        t_anim += 1.0
        self.play(Create(c30), Write(lbl30), Create(c60), Write(lbl60), run_time=1.8)
        t_anim += 1.8
        self.play(Create(c45), Write(lbl45), run_time=1.8)
        t_anim += 1.8
        self.play(Create(summary_box), Write(sum_head), FadeIn(row1), FadeIn(row2), FadeIn(row3), run_time=2.2)
        t_anim += 2.2
        self.wait(max(0.5, dur_5 - t_anim + 0.8))