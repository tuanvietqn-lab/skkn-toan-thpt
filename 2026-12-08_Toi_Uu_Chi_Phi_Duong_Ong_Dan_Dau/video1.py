import asyncio
import os
import edge_tts
from mutagen.mp3 import MP3
from manim import *

# ==========================================
# CẤU HÌNH GIỌNG ĐỌC TIẾNG VIỆT (EDGE-TTS)
# ==========================================
# Giọng nam: "vi-VN-NamMinhNeural"
# Đổi sang giọng nữ: "vi-VN-HoaiMyNeural"
VOICE = "vi-VN-NamMinhNeural"
AUDIO_DIR = "tts_audio"


def create_voiceover(text: str, index: int) -> tuple[str, float]:
    """Tạo file âm thanh .mp3 từ văn bản và trả về (đường dẫn, thời lượng)."""
    os.makedirs(AUDIO_DIR, exist_ok=True)
    filepath = os.path.join(AUDIO_DIR, f"scene_{index}.mp3")

    async def _generate():
        communicate = edge_tts.Communicate(text, VOICE, rate="+0%")
        await communicate.save(filepath)

    asyncio.run(_generate())
    duration = MP3(filepath).info.length
    return filepath, duration


class ToiUuDuongOng(Scene):
    def highlight_segment(self, p1, p2, color=ORANGE, width=9, run_time=1.0):
        """Làm nổi bật một đoạn thẳng (an toàn với các đối tượng always_redraw)."""
        glow = Line(p1, p2, color=color, stroke_width=width)
        self.play(FadeIn(glow, run_time=run_time * 0.35))
        self.play(FadeOut(glow, run_time=run_time * 0.65))

    def highlight_dynamic_label(self, mobj, color=ORANGE, scale_factor=1.45, run_time=0.9):
        """Làm nổi bật nhãn đang dùng always_redraw thông qua bản sao tạm."""
        temp = mobj.copy().clear_updaters()
        self.add(temp)
        self.play(Indicate(temp, color=color, scale_factor=scale_factor), run_time=run_time)
        self.remove(temp)

    def construct(self):
        # --------------------------------------------------
        # TIÊU ĐỀ CHUNG
        # --------------------------------------------------
        title = Text(
            "Bài toán tối ưu chi phí đường ống dẫn dầu",
            font="Arial",
            font_size=30,
            color=BLUE_B,
            weight=BOLD,
        ).to_edge(UP, buff=0.3)

        divider = DashedLine(
            start=np.array([-0.2, 2.8, 0]),
            end=np.array([-0.2, -3.5, 0]),
            color=GREY_D,
        )

        # --------------------------------------------------
        # THIẾT LẬP MÔ HÌNH HÌNH HỌC (NỬA BÊN TRÁI)
        # Tỉ lệ: 1 km = 0.4 đơn vị Manim -> AB = 2.4, BC = 4.8
        # --------------------------------------------------
        SCALE = 0.4
        pt_B = np.array([-5.8, -1.6, 0])
        pt_C = pt_B + RIGHT * (12 * SCALE)  # (-1.0, -1.6, 0)
        pt_A = pt_B + UP * (6 * SCALE)      # (-5.8,  0.8, 0)

        x_tracker = ValueTracker(4.5)  # Vị trí khởi tạo của M

        def get_M():
            return pt_B + RIGHT * (x_tracker.get_value() * SCALE)

        # Vùng biển & Vùng đất liền
        sea_rect = Rectangle(
            width=5.8, height=3.0,
            fill_color=BLUE_E, fill_opacity=0.25, stroke_width=0
        ).move_to(np.array([-3.4, -0.1, 0]))

        land_rect = Rectangle(
            width=5.8, height=1.35,
            fill_color=GREEN_E, fill_opacity=0.25, stroke_width=0
        ).move_to(np.array([-3.4, -2.28, 0]))

        lbl_sea = Text("Biển (5 tỷ/km)", font="Arial", font_size=18, color=BLUE_B)
        lbl_sea.move_to(np.array([-2.1, 0.9, 0]))

        lbl_land = Text("Bờ biển (3 tỷ/km)", font="Arial", font_size=18, color=GREEN_B)
        lbl_land.move_to(np.array([-3.4, -2.72, 0]))

        # Các đoạn cố định
        line_BC = Line(pt_B, pt_C, color=WHITE, stroke_width=3)
        line_AB = DashedLine(pt_A, pt_B, color=GREY_B, stroke_width=2.5)
        right_angle = RightAngle(
            Line(pt_B, pt_A), Line(pt_B, pt_C), length=0.25, color=GREY_B
        )

        # Dấu ngoặc hiển thị tổng độ dài BC = 12 km
        brace_BC = Brace(line_BC, DOWN, buff=0.52, color=GREY_B)
        lbl_BC = MathTex("12\\text{ km}", font_size=22, color=GREY_A).next_to(brace_BC, DOWN, buff=0.06)

        # Các điểm cố định
        dot_A = Dot(pt_A, color=RED, radius=0.09)
        dot_B = Dot(pt_B, color=WHITE, radius=0.07)
        dot_C = Dot(pt_C, color=GREEN, radius=0.09)

        lbl_A = VGroup(
            MathTex("A", font_size=28, color=RED),
            Text("(Giàn khoan)", font="Arial", font_size=16, color=RED_B),
        ).arrange(RIGHT, buff=0.08).next_to(dot_A, UP, buff=0.12)

        lbl_B = MathTex("B", font_size=26).next_to(dot_B, DOWN + LEFT, buff=0.1)

        lbl_C = VGroup(
            MathTex("C", font_size=28, color=GREEN),
            Text("(Nhà máy)", font="Arial", font_size=16, color=GREEN_B),
        ).arrange(DOWN, buff=0.04).next_to(dot_C, RIGHT, buff=0.1)

        lbl_AB = MathTex("6\\text{ km}", font_size=23, color=GREY_A).next_to(line_AB, LEFT, buff=0.1)

        # Các đối tượng động theo điểm M
        dot_M = always_redraw(lambda: Dot(get_M(), color=YELLOW, radius=0.09))
        lbl_M = always_redraw(
            lambda: MathTex("M", font_size=26, color=YELLOW).next_to(dot_M, DOWN, buff=0.12)
        )
        line_AM = always_redraw(
            lambda: Line(pt_A, get_M(), color=YELLOW, stroke_width=4)
        )
        line_MC = always_redraw(
            lambda: Line(get_M(), pt_C, color=GREEN_C, stroke_width=4.5)
        )
        lbl_x = always_redraw(
            lambda: MathTex("x", font_size=24, color=YELLOW).move_to(
                (pt_B + get_M()) / 2 + DOWN * 0.25
            ) if x_tracker.get_value() > 0.8 else VGroup()
        )
        lbl_12_x = always_redraw(
            lambda: MathTex("12-x", font_size=22, color=GREEN_B).move_to(
                (get_M() + pt_C) / 2 + UP * 0.25
            ) if x_tracker.get_value() < 10.5 else VGroup()
        )

        # ==================================================
        # CẢNH 1: MỞ ĐẦU & MÔ HÌNH HÓA BÀI TOÁN
        # ==================================================
        voice_1 = (
            "Chào các em! Hôm nay chúng ta cùng giải một bài toán thực tế rất hay "
            "về ứng dụng đạo hàm để tối ưu chi phí. Ta có giàn khoan A ở ngoài biển, "
            "cách bờ biển thẳng B C một khoảng A B bằng 6 ki-lô-mét. "
            "Nhà máy lọc dầu C nằm trên bờ, cách điểm B một khoảng 12 ki-lô-mét. "
            "Ta cần nối đường ống từ A tới điểm tiếp bờ M, rồi đi dọc bờ tới C. "
            "Biết giá làm ống dưới biển là 5 tỷ một ki-lô-mét, còn trên bờ là 3 tỷ một ki-lô-mét. "
            "Câu hỏi đặt ra là: đặt điểm M ở đâu để tổng chi phí là thấp nhất?"
        )
        audio_1, dur_1 = create_voiceover(voice_1, 1)
        self.add_sound(audio_1)

        t0 = self.renderer.time
        self.play(Write(title), Create(divider), FadeIn(sea_rect, land_rect), run_time=1.8)
        self.play(
            Create(line_BC), Create(line_AB), Create(right_angle),
            FadeIn(dot_A, dot_B, dot_C),
            Write(lbl_A), Write(lbl_B), Write(lbl_C), Write(lbl_AB),
            run_time=2.2,
        )
        # Nhấn mạnh giàn khoan A và khoảng cách AB = 6 km
        self.play(
            Indicate(VGroup(dot_A, lbl_A), color=ORANGE, scale_factor=1.2),
            Indicate(lbl_AB, color=ORANGE, scale_factor=1.35),
            run_time=1.5,
        )
        self.highlight_segment(pt_A, pt_B, color=ORANGE, width=7, run_time=1.0)

        # Nhấn mạnh nhà máy C và khoảng cách BC = 12 km
        self.play(
            FadeIn(brace_BC, lbl_BC),
            Indicate(VGroup(dot_C, lbl_C), color=YELLOW, scale_factor=1.2),
            Indicate(lbl_BC, color=YELLOW, scale_factor=1.35),
            run_time=1.8,
        )
        self.highlight_segment(pt_B, pt_C, color=YELLOW, width=7, run_time=0.9)

        # Xuất hiện đường ống AM, MC và điểm M
        self.play(
            Create(line_AM), Create(line_MC),
            FadeIn(dot_M), Write(lbl_M), Write(lbl_x),
            Write(lbl_sea), Write(lbl_land),
            run_time=1.8,
        )
        # Nhấn mạnh đường ống AM -> M -> MC
        self.highlight_segment(pt_A, get_M(), color=ORANGE, width=8, run_time=0.9)
        self.play(Flash(dot_M, color=YELLOW, line_length=0.22), run_time=0.6)
        self.highlight_segment(get_M(), pt_C, color=PURE_GREEN, width=8, run_time=0.9)

        # Nhấn mạnh đơn giá 5 tỷ/km dưới biển và 3 tỷ/km trên bờ
        self.play(Indicate(lbl_sea, color=YELLOW, scale_factor=1.3), run_time=1.1)
        self.play(Indicate(lbl_land, color=YELLOW, scale_factor=1.3), run_time=1.1)

        # Trượt điểm M minh họa câu hỏi đặt M ở đâu
        self.play(x_tracker.animate.set_value(8.5), run_time=1.5)
        self.play(x_tracker.animate.set_value(4.5), run_time=1.5)

        elapsed = self.renderer.time - t0
        self.wait(max(0.5, dur_1 - elapsed))

        # ==================================================
        # CẢNH 2: BIỂU DIỄN ĐỘ DÀI CÁC ĐOẠN ĐƯỜNG ỐNG
        # ==================================================
        voice_2 = (
            "Để giải quyết bài toán này, bước một ta đặt khoảng cách B M bằng x, "
            "với x nằm trong đoạn từ 0 đến 12. Nhìn vào tam giác A B M vuông tại B, "
            "áp dụng định lý Pi-ta-go, ta tính ngay được độ dài đoạn ống dưới biển A M "
            "bằng căn bậc hai của x bình cộng 36. "
            "Còn đoạn ống chạy dọc bờ biển M C sẽ bằng tổng độ dài 12 trừ đi x."
        )
        audio_2, dur_2 = create_voiceover(voice_2, 2)
        self.add_sound(audio_2)

        t0 = self.renderer.time
        tri_ABM = Polygon(
            pt_A, pt_B, get_M(),
            fill_color=BLUE, fill_opacity=0.28, stroke_width=0
        )

        # Nội dung bên phải
        step1_title = Text("1. Biểu diễn độ dài theo x:", font="Arial", font_size=24, color=YELLOW, weight=BOLD)
        step1_title.move_to(np.array([0.2, 2.3, 0]), aligned_edge=LEFT)

        cond_group = VGroup(
            Text("Điều kiện:", font="Arial", font_size=22),
            MathTex(r"0 \le x \le 12", font_size=28, color=BLUE_B),
        ).arrange(RIGHT, buff=0.15).next_to(step1_title, DOWN, buff=0.3, aligned_edge=LEFT)

        am_text = Text("Đoạn dưới biển (Pythagore):", font="Arial", font_size=21, color=GREY_A)
        am_text.next_to(cond_group, DOWN, buff=0.35, aligned_edge=LEFT)
        am_eq = MathTex(r"AM = \sqrt{AB^2 + BM^2} = \sqrt{x^2 + 36}", font_size=28, color=YELLOW)
        am_eq.next_to(am_text, DOWN, buff=0.2, aligned_edge=LEFT)

        mc_text = Text("Đoạn trên bờ biển:", font="Arial", font_size=21, color=GREY_A)
        mc_text.next_to(am_eq, DOWN, buff=0.35, aligned_edge=LEFT)
        mc_eq = MathTex(r"MC = BC - BM = 12 - x", font_size=28, color=GREEN_C)
        mc_eq.next_to(mc_text, DOWN, buff=0.2, aligned_edge=LEFT)

        # Nhấn mạnh BM = x và điều kiện 0 <= x <= 12
        self.play(Write(step1_title), Write(cond_group), run_time=1.8)
        self.highlight_segment(pt_B, get_M(), color=YELLOW, width=8, run_time=0.9)
        self.highlight_dynamic_label(lbl_x, color=ORANGE, scale_factor=1.5, run_time=0.8)

        # Nhấn mạnh tam giác ABM vuông tại B và đoạn AM
        self.play(
            FadeIn(tri_ABM),
            Indicate(right_angle, color=YELLOW, scale_factor=1.5),
            run_time=1.2,
        )
        self.highlight_segment(pt_A, get_M(), color=ORANGE, width=9, run_time=1.0)
        self.play(Write(am_text), Write(am_eq), run_time=2.2)

        # Nhấn mạnh đoạn MC = 12 - x
        self.play(FadeOut(tri_ABM), FadeIn(lbl_12_x), run_time=0.8)
        self.highlight_segment(get_M(), pt_C, color=PURE_GREEN, width=9, run_time=1.0)
        self.highlight_dynamic_label(lbl_12_x, color=YELLOW, scale_factor=1.4, run_time=0.8)
        self.play(Write(mc_text), Write(mc_eq), run_time=2.0)

        elapsed = self.renderer.time - t0
        self.wait(max(0.5, dur_2 - elapsed))

        # ==================================================
        # CẢNH 3: LẬP HÀM TỔNG CHI PHÍ C(x)
        # ==================================================
        voice_3 = (
            "Bước hai, ta lập hàm tổng chi phí C theo biến x. "
            "Lấy 5 tỷ nhân với đoạn A M, cộng với 3 tỷ nhân với đoạn M C. "
            "Thay các biểu thức vừa tìm được vào và thu gọn, ta có hàm C x bằng "
            "5 nhân căn bậc hai của x bình cộng 36, trừ 3 x, cộng 36. "
            "Bây giờ, bài toán thực tế đã trở thành tìm giá trị nhỏ nhất của hàm C x "
            "trên đoạn từ 0 đến 12."
        )
        audio_3, dur_3 = create_voiceover(voice_3, 3)
        self.add_sound(audio_3)

        t0 = self.renderer.time
        step1_all = VGroup(step1_title, cond_group, am_text, am_eq, mc_text, mc_eq)
        self.play(FadeOut(step1_all), run_time=0.7)

        step2_title = Text("2. Hàm tổng chi phí (tỷ đồng):", font="Arial", font_size=24, color=YELLOW, weight=BOLD)
        step2_title.move_to(np.array([0.2, 2.3, 0]), aligned_edge=LEFT)

        cx_1 = MathTex(r"C(x) = 5 \cdot AM + 3 \cdot MC", font_size=30)
        cx_1.next_to(step2_title, DOWN, buff=0.4, aligned_edge=LEFT)

        cx_2 = MathTex(r"C(x) = 5\sqrt{x^2 + 36} + 3(12 - x)", font_size=29)
        cx_2.next_to(cx_1, DOWN, buff=0.4, aligned_edge=LEFT)

        cx_3 = MathTex(r"C(x) = 5\sqrt{x^2 + 36} - 3x + 36", font_size=30, color=YELLOW)
        cx_3.next_to(cx_2, DOWN, buff=0.45, aligned_edge=LEFT)
        cx_box = SurroundingRectangle(cx_3, color=YELLOW, buff=0.14)

        goal_group = VGroup(
            Text("Tìm GTNN trên", font="Arial", font_size=22, color=BLUE_B),
            MathTex(r"[0; 12]", font_size=28, color=BLUE_B),
        ).arrange(RIGHT, buff=0.12).next_to(cx_box, DOWN, buff=0.45, aligned_edge=LEFT)

        self.play(Write(step2_title), Write(cx_1), run_time=1.8)
        # Nhấn mạnh 5 tỷ * AM trên hình vẽ
        self.play(Indicate(lbl_sea, color=YELLOW, scale_factor=1.25), run_time=0.8)
        self.highlight_segment(pt_A, get_M(), color=ORANGE, width=8, run_time=0.8)
        # Nhấn mạnh 3 tỷ * MC trên hình vẽ
        self.play(Indicate(lbl_land, color=YELLOW, scale_factor=1.25), run_time=0.8)
        self.highlight_segment(get_M(), pt_C, color=PURE_GREEN, width=8, run_time=0.8)

        self.play(Write(cx_2), run_time=2.0)
        self.play(Write(cx_3), Create(cx_box), run_time=2.0)
        self.play(Write(goal_group), Indicate(lbl_BC, color=BLUE_B, scale_factor=1.3), run_time=1.6)

        elapsed = self.renderer.time - t0
        self.wait(max(0.5, dur_3 - elapsed))

        # ==================================================
        # CẢNH 4: TÍNH ĐẠO HÀM & TÌM ĐIỂM TỚI HẠN
        # ==================================================
        voice_4 = (
            "Bước ba, ta tính đạo hàm C phẩy x. "
            "Áp dụng công thức đạo hàm của căn u, ta được C phẩy x bằng "
            "5 x chia cho căn bậc hai của x bình cộng 36, trừ đi 3. "
            "Cho đạo hàm bằng 0, chuyển vế và bình phương hai vế vì x không âm, "
            "ta rút gọn được 16 x bình bằng 324. "
            "Từ đó tìm ra nghiệm dương duy nhất là x bằng 4 phẩy 5, "
            "hoàn toàn thỏa mãn điều kiện nằm trong đoạn từ 0 đến 12."
        )
        audio_4, dur_4 = create_voiceover(voice_4, 4)
        self.add_sound(audio_4)

        t0 = self.renderer.time
        self.play(FadeOut(step2_title, cx_1, cx_2, cx_box, goal_group), run_time=0.7)
        self.play(
            cx_3.animate.scale(0.88).move_to(np.array([0.2, 2.35, 0]), aligned_edge=LEFT),
            run_time=0.8,
        )

        step3_title = Text("3. Tính đạo hàm và tìm nghiệm:", font="Arial", font_size=23, color=YELLOW, weight=BOLD)
        step3_title.next_to(cx_3, DOWN, buff=0.3, aligned_edge=LEFT)

        deriv_eq = MathTex(r"C'(x) = \frac{5x}{\sqrt{x^2 + 36}} - 3", font_size=30, color=BLUE_B)
        deriv_eq.next_to(step3_title, DOWN, buff=0.28, aligned_edge=LEFT)

        solve_1 = MathTex(r"C'(x) = 0 \Leftrightarrow 5x = 3\sqrt{x^2 + 36}", font_size=28)
        solve_1.next_to(deriv_eq, DOWN, buff=0.3, aligned_edge=LEFT)

        solve_2 = MathTex(r"\Leftrightarrow 25x^2 = 9(x^2 + 36) \Leftrightarrow 16x^2 = 324", font_size=27)
        solve_2.next_to(solve_1, DOWN, buff=0.28, aligned_edge=LEFT)

        solve_3 = VGroup(
            MathTex(r"\Rightarrow x = 4{,}5", font_size=30, color=GREEN),
            MathTex(r"\checkmark", font_size=32, color=GREEN),
            MathTex(r"\in [0; 12]", font_size=26, color=GREEN_B),
        ).arrange(RIGHT, buff=0.15).next_to(solve_2, DOWN, buff=0.3, aligned_edge=LEFT)

        self.play(Write(step3_title), Write(deriv_eq), run_time=2.5)
        self.play(Write(solve_1), run_time=2.2)
        self.play(Write(solve_2), run_time=2.2)
        self.play(Write(solve_3), Flash(dot_M, color=GREEN, line_length=0.22), run_time=1.8)

        elapsed = self.renderer.time - t0
        self.wait(max(0.5, dur_4 - elapsed))

        # ==================================================
        # CẢNH 5: SO SÁNH GIÁ TRỊ & KẾT LUẬN TRỰC QUAN
        # ==================================================
        voice_5 = (
            "Bước cuối cùng, ta tính giá trị của hàm chi phí tại hai đầu mút "
            "và tại điểm x bằng 4 phẩy 5. Tại x bằng 0, chi phí là 66 tỷ đồng. "
            "Tại x bằng 12, chi phí khoảng 67 phẩy 08 tỷ đồng. "
            "Còn tại x bằng 4 phẩy 5, chi phí chỉ còn 60 tỷ đồng. "
            "Như vậy, tổng chi phí lắp đặt nhỏ nhất là 60 tỷ đồng, "
            "đạt được khi điểm tiếp bờ M cách B đúng 4 phẩy 5 ki-lô-mét. "
            "Chúc các em học tốt!"
        )
        audio_5, dur_5 = create_voiceover(voice_5, 5)
        self.add_sound(audio_5)

        t0 = self.renderer.time
        self.play(FadeOut(cx_3, step3_title, deriv_eq, solve_1, solve_2, solve_3), run_time=0.7)

        step4_title = Text("4. So sánh giá trị & Kết luận:", font="Arial", font_size=24, color=YELLOW, weight=BOLD)
        step4_title.move_to(np.array([0.2, 2.3, 0]), aligned_edge=LEFT)

        val_0 = VGroup(
            MathTex(r"C(0) = 66", font_size=30),
            Text("(tỷ đồng)", font="Arial", font_size=22, color=GREY_A),
        ).arrange(RIGHT, buff=0.15).next_to(step4_title, DOWN, buff=0.38, aligned_edge=LEFT)

        val_12 = VGroup(
            MathTex(r"C(12) \approx 67{,}08", font_size=30),
            Text("(tỷ đồng)", font="Arial", font_size=22, color=GREY_A),
        ).arrange(RIGHT, buff=0.15).next_to(val_0, DOWN, buff=0.3, aligned_edge=LEFT)

        val_opt = VGroup(
            MathTex(r"C(4{,}5) = 60", font_size=32, color=YELLOW),
            Text("(tỷ đồng)", font="Arial", font_size=22, color=YELLOW),
            MathTex(r"\checkmark", font_size=32, color=GREEN),
        ).arrange(RIGHT, buff=0.15).next_to(val_12, DOWN, buff=0.35, aligned_edge=LEFT)
        val_opt_box = SurroundingRectangle(val_opt, color=GREEN, buff=0.12)

        concl_line1 = VGroup(
            Text("Chi phí nhỏ nhất:", font="Arial", font_size=23, color=WHITE),
            Text("60 tỷ đồng", font="Arial", font_size=25, color=YELLOW, weight=BOLD),
        ).arrange(RIGHT, buff=0.12)

        concl_line2 = VGroup(
            Text("Đạt được khi:", font="Arial", font_size=23, color=WHITE),
            MathTex(r"x = 4{,}5\text{ km}", font_size=30, color=GREEN),
        ).arrange(RIGHT, buff=0.12)

        concl_group = VGroup(concl_line1, concl_line2).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        concl_group.next_to(val_opt_box, DOWN, buff=0.45, aligned_edge=LEFT)
        concl_box = SurroundingRectangle(concl_group, color=BLUE_B, buff=0.18, corner_radius=0.12)

        self.play(Write(step4_title), run_time=1.0)

        # Trượt M về x = 0 và nhấn mạnh tại B
        self.play(x_tracker.animate.set_value(0.0), Write(val_0), run_time=1.8)
        self.play(Flash(dot_B, color=ORANGE, line_length=0.22), run_time=0.6)

        # Trượt M về x = 12 và nhấn mạnh tại C
        self.play(x_tracker.animate.set_value(12.0), Write(val_12), run_time=1.8)
        self.play(Flash(dot_C, color=GREEN, line_length=0.22), run_time=0.6)

        # Trượt M về vị trí tối ưu x = 4.5 và làm sáng đường ống tối ưu A -> M -> C
        self.play(
            x_tracker.animate.set_value(4.5),
            Write(val_opt),
            Create(val_opt_box),
            run_time=2.0,
        )
        self.play(Flash(dot_M, color=YELLOW, line_length=0.28), run_time=0.6)
        self.highlight_segment(pt_A, get_M(), color=ORANGE, width=9, run_time=0.8)
        self.highlight_segment(get_M(), pt_C, color=PURE_GREEN, width=9, run_time=0.8)

        # Hiện kết luận cuối cùng & nhấn mạnh đoạn BM = 4.5 km
        self.play(Write(concl_group), Create(concl_box), run_time=1.8)
        self.highlight_segment(pt_B, get_M(), color=YELLOW, width=8, run_time=0.9)

        elapsed = self.renderer.time - t0
        self.wait(max(1.0, dur_5 - elapsed))