import os
import asyncio
import edge_tts
from mutagen.mp3 import MP3
from manim import *

# Cấu hình giọng đọc AI tiếng Việt
# Đổi sang "vi-VN-HoaiMyNeural" nếu muốn dùng giọng nữ
VOICE = "vi-VN-NamMinhNeural"
AUDIO_DIR = "tts_audio"

def create_voiceover(text: str, index: int) -> tuple[str, float]:
    """Tạo file mp3 bằng edge-tts và trả về (đường dẫn, thời lượng giây)."""
    os.makedirs(AUDIO_DIR, exist_ok=True)
    filepath = os.path.join(AUDIO_DIR, f"scene_{index}.mp3")

    async def _generate():
        communicate = edge_tts.Communicate(text, VOICE)
        await communicate.save(filepath)

    asyncio.run(_generate())
    duration = MP3(filepath).info.length
    return filepath, duration


class GocNhinTranhScene(Scene):
    def wait_for_audio(self, duration: float, elapsed: float = 0.0, buffer: float = 0.35):
        """Đợi phần thời gian còn lại để âm thanh và hình ảnh khớp hoàn toàn."""
        remaining = duration - elapsed + buffer
        if remaining > 0:
            self.wait(remaining)

    def construct(self):
        # ==========================================================
        # CẢNH 1: GIỚI THIỆU BÀI TOÁN & MINH HỌA HÌNH HỌC
        # ==========================================================
        text_1 = (
            "Chào các em! Hôm nay chúng ta sẽ giải một bài toán thực tế rất thú vị: "
            "đứng cách bức tranh bao xa trong bảo tàng thì có góc nhìn đẹp nhất, "
            "tức là góc nhìn lớn nhất? Dựa vào đề bài, ta có mắt người xem ở điểm M, "
            "chiếu vuông góc lên tường tại H. Khoảng cách từ H đến mép dưới A của tranh là một mét, "
            "đến mép trên B là bốn mét, và khoảng cách từ người đến tường là x."
        )
        audio_1, dur_1 = create_voiceover(text_1, 1)

        # Hệ tọa độ trực quan ở nửa trái màn hình
        wall_x = -5.6
        floor_y = -2.6
        eye_y = -1.6  # Độ cao 1.6m -> H(-5.6, -1.6)
        scale = 0.85  # 1m trên thực tế = 0.85 đơn vị Manim

        H_pt = np.array([wall_x, eye_y, 0])
        A_pt = np.array([wall_x, eye_y + 1.0 * scale, 0])
        B_pt = np.array([wall_x, eye_y + 4.0 * scale, 0])
        M_pt = np.array([wall_x + 2.8 * scale, eye_y, 0])  # Vị trí ban đầu x = 2.8

        # Vẽ tường và sàn nhà
        wall = Line(
            np.array([wall_x, floor_y, 0]),
            np.array([wall_x, B_pt[1] + 0.6, 0]),
            color=GREY_B,
            stroke_width=5,
        )
        floor = Line(
            np.array([wall_x - 0.3, floor_y, 0]),
            np.array([-1.0, floor_y, 0]),
            color=GREY_B,
            stroke_width=4,
        )
        # Bức tranh AB
        painting = Line(A_pt, B_pt, color=YELLOW, stroke_width=10)
        # Đường gióng ngang MH
        hm_line = DashedLine(H_pt, M_pt, color=BLUE_C, stroke_width=3)
        right_angle = RightAngle(
            Line(H_pt, A_pt), hm_line, length=0.22, color=GREY_A
        )

        # Điểm & nhãn
        dot_H = Dot(H_pt, color=WHITE, radius=0.06)
        dot_A = Dot(A_pt, color=YELLOW, radius=0.07)
        dot_B = Dot(B_pt, color=YELLOW, radius=0.07)
        dot_M = Dot(M_pt, color=RED_C, radius=0.08)

        lbl_H = MathTex("H").scale(0.65).next_to(H_pt, LEFT, buff=0.12)
        lbl_A = MathTex("A").scale(0.65).next_to(A_pt, LEFT, buff=0.12)
        lbl_B = MathTex("B").scale(0.65).next_to(B_pt, LEFT, buff=0.12)
        lbl_M = MathTex("M").scale(0.65).next_to(M_pt, DOWN, buff=0.15)

        lbl_HA = MathTex(r"1\text{ m}", color=YELLOW_B).scale(0.55).next_to(
            Line(H_pt, A_pt).get_center(), RIGHT, buff=0.12
        )
        lbl_HB = MathTex(r"4\text{ m}", color=YELLOW_B).scale(0.55).next_to(
            Line(H_pt, B_pt).get_center(), LEFT, buff=0.45
        )
        brace_HB = BraceBetweenPoints(
            H_pt + LEFT * 0.4, B_pt + LEFT * 0.4, direction=LEFT, color=YELLOW_B
        )
        lbl_x = MathTex("x", color=BLUE_C).scale(0.65).next_to(hm_line, DOWN, buff=0.12)

        # Người xem đơn giản (đường thẳng đứng từ sàn lên M)
        person_body = Line(
            np.array([M_pt[0], floor_y, 0]), M_pt, color=RED_C, stroke_width=3
        )

        # Tiêu đề bên phải
        title = VGroup(
            Text("Tìm ", font="Arial", font_size=30),
            MathTex("x"),
            Text(" để góc nhìn ", font="Arial", font_size=30),
            MathTex(r"\theta(x)"),
            Text(" lớn nhất", font="Arial", font_size=30),
        ).arrange(RIGHT, buff=0.1).to_edge(RIGHT, buff=0.55).shift(UP * 2.6)
        title_line = Underline(title, color=YELLOW)

        self.add_sound(audio_1)
        self.play(
            Create(wall),
            Create(floor),
            Write(title),
            Create(title_line),
            run_time=1.8,
        )
        self.play(
            Create(painting),
            FadeIn(dot_A, dot_B, lbl_A, lbl_B),
            Create(person_body),
            FadeIn(dot_M, lbl_M),
            run_time=2.2,
        )
        self.play(
            Create(hm_line),
            Create(right_angle),
            FadeIn(dot_H, lbl_H, lbl_x, lbl_HA),
            run_time=2.0,
        )
        self.play(Create(brace_HB), Write(lbl_HB), run_time=1.5)
        self.wait_for_audio(dur_1, elapsed=7.5)

        # ==========================================================
        # CẢNH 2: THIẾT LẬP GÓC NHÌN & HÀM LƯỢNG GIÁC
        # ==========================================================
        text_2 = (
            "Gọi góc H M A là an-pha, góc H M B là bê-ta. "
            "Khi đó góc nhìn bức tranh thê-ta theo x chính bằng bê-ta trừ an-pha. "
            "Trong hai tam giác vuông H M A và H M B, ta dễ dàng tính được "
            "tang của an-pha bằng một phần x, và tang của bê-ta bằng bốn phần x. "
            "Vì góc thê-ta nhọn, ta dùng công thức tang của một hiệu để tính tang thê-ta."
        )
        audio_2, dur_2 = create_voiceover(text_2, 2)

        # Nối MA, MB và tô màu các góc
        line_MA = Line(M_pt, A_pt, color=BLUE_C, stroke_width=2.5)
        line_MB = Line(M_pt, B_pt, color=GREEN_C, stroke_width=2.5)

        angle_alpha = Angle(hm_line, line_MA, radius=0.55, quadrant=(-1, -1), color=BLUE_C)
        angle_beta = Angle(hm_line, line_MB, radius=0.85, quadrant=(-1, -1), color=GREEN_C)
        angle_theta = Angle(line_MA, line_MB, radius=1.15, quadrant=(-1, -1), color=ORANGE)

        lbl_alpha = MathTex(r"\alpha", color=BLUE_C).scale(0.55).move_to(
            M_pt + LEFT * 0.72 + UP * 0.14
        )
        lbl_beta = MathTex(r"\beta", color=GREEN_C).scale(0.55).move_to(
            M_pt + LEFT * 0.96 + UP * 0.45
        )
        lbl_theta = MathTex(r"\theta", color=ORANGE).scale(0.6).move_to(
            M_pt + LEFT * 1.15 + UP * 0.85
        )

        # Công thức bên phải
        eq_theta = MathTex(r"\theta(x) = \beta - \alpha").scale(0.85)
        eq_tan_ab = MathTex(
            r"\tan \alpha = \frac{1}{x}, \qquad \tan \beta = \frac{4}{x}"
        ).scale(0.85)
        eq_tan_diff = MathTex(
            r"\tan \theta(x) = \tan(\beta - \alpha) = \frac{\tan \beta - \tan \alpha}{1 + \tan \beta \cdot \tan \alpha}"
        ).scale(0.75)

        right_group_2 = VGroup(eq_theta, eq_tan_ab, eq_tan_diff).arrange(
            DOWN, aligned_edge=LEFT, buff=0.45
        ).next_to(title_line, DOWN, buff=0.6).to_edge(RIGHT, buff=0.45)

        self.add_sound(audio_2)
        self.play(Create(line_MA), Create(line_MB), run_time=1.5)
        self.play(
            Create(angle_alpha), Write(lbl_alpha),
            Create(angle_beta), Write(lbl_beta),
            run_time=1.8,
        )
        self.play(Create(angle_theta), Write(lbl_theta), Write(eq_theta), run_time=1.8)
        self.play(Write(eq_tan_ab), run_time=2.0)
        self.play(Write(eq_tan_diff), run_time=2.4)
        self.wait_for_audio(dur_2, elapsed=9.5)

        # ==========================================================
        # CẢNH 3: RÚT GỌN BIỂU THỨC tan(theta(x))
        # ==========================================================
        text_3 = (
            "Thay tang bê-ta và tang an-pha vào công thức, trên tử ta có "
            "bốn phần x trừ một phần x bằng ba phần x. Dưới mẫu là một cộng bốn phần x bình phương. "
            "Nhân cả tử và mẫu với x, ta rút gọn được tang thê-ta bằng ba phần x cộng bốn phần x."
        )
        audio_3, dur_3 = create_voiceover(text_3, 3)

        step_sub = MathTex(
            r"\tan \theta(x) = \frac{\frac{4}{x} - \frac{1}{x}}{1 + \frac{4}{x} \cdot \frac{1}{x}}"
        ).scale(0.85)
        step_mid = MathTex(
            r"\tan \theta(x) = \frac{\frac{3}{x}}{1 + \frac{4}{x^2}}"
        ).scale(0.85)
        step_final = MathTex(
            r"\tan \theta(x) = \frac{3}{x + \frac{4}{x}}", color=YELLOW
        ).scale(0.95)
        box_final = SurroundingRectangle(step_final, color=YELLOW, buff=0.18)

        right_group_3 = VGroup(step_sub, step_mid, step_final).arrange(
            DOWN, aligned_edge=LEFT, buff=0.45
        ).next_to(title_line, DOWN, buff=0.6).to_edge(RIGHT, buff=0.8)
        box_final.move_to(step_final.get_center())

        self.add_sound(audio_3)
        self.play(FadeOut(right_group_2), run_time=0.8)
        self.play(Write(step_sub), run_time=2.2)
        self.play(Write(step_mid), run_time=2.0)
        self.play(Write(step_final), Create(box_final), run_time=2.2)
        self.wait_for_audio(dur_3, elapsed=7.2)

        # ==========================================================
        # CẢNH 4: TÌM GIÁ TRỊ LỚN NHẤT BẰNG BẤT ĐẲNG THỨC CÔ-SI
        # ==========================================================
        text_4 = (
            "Vì hàm tang đồng biến đối với góc nhọn, nên góc nhìn lớn nhất "
            "khi tang của nó lớn nhất, nghĩa là mẫu số x cộng bốn phần x phải nhỏ nhất. "
            "Áp dụng bất đẳng thức Cô-si cho hai số dương x và bốn phần x, "
            "ta có tổng này luôn lớn hơn hoặc bằng bốn. Do đó tang thê-ta nhỏ hơn hoặc bằng ba phần tư. "
            "Dấu bằng xảy ra khi x bằng bốn phần x, tức là x bằng hai mét."
        )
        audio_4, dur_4 = create_voiceover(text_4, 4)

        note_tan = VGroup(
            Text("Hàm tan đồng biến trên ", font="Arial", font_size=22),
            MathTex(r"(0; \frac{\pi}{2})").scale(0.7),
            Text(" nên:", font="Arial", font_size=22),
        ).arrange(RIGHT, buff=0.08)

        cauchy_1 = MathTex(
            r"x + \frac{4}{x} \ge 2\sqrt{x \cdot \frac{4}{x}} = 4", color=RED_B
        ).scale(0.85)
        cauchy_2 = MathTex(
            r"\Rightarrow \tan \theta(x) \le \frac{3}{4}"
        ).scale(0.85)
        eq_cond = VGroup(
            Text("Dấu '=' xảy ra khi: ", font="Arial", font_size=22),
            MathTex(r"x = \frac{4}{x} \iff x = 2\text{ m}", color=GREEN_C).scale(0.8),
        ).arrange(RIGHT, buff=0.1)

        right_group_4 = VGroup(note_tan, cauchy_1, cauchy_2, eq_cond).arrange(
            DOWN, aligned_edge=LEFT, buff=0.4
        ).next_to(title_line, DOWN, buff=0.55).to_edge(RIGHT, buff=0.45)

        self.add_sound(audio_4)
        self.play(
            FadeOut(step_sub, step_mid, step_final, box_final),
            run_time=0.8,
        )
        self.play(Write(note_tan), run_time=1.8)
        self.play(Write(cauchy_1), run_time=2.5)
        self.play(Write(cauchy_2), run_time=1.8)
        self.play(Write(eq_cond), run_time=2.2)
        self.wait_for_audio(dur_4, elapsed=9.1)

        # ==========================================================
        # CẢNH 5: TÍNH GÓC LỚN NHẤT & KẾT LUẬN
        # ==========================================================
        text_5 = (
            "Khi đứng cách tường đúng hai mét, ta có tang thê-ta lớn nhất bằng ba phần tư. "
            "Bấm máy tính hàm ngược của tang, ta tìm được góc nhìn lớn nhất "
            "xấp xỉ ba mươi sáu phẩy tám mươi bảy độ. "
            "Vậy câu trả lời là hai mét và khoảng ba mươi sáu phẩy tám mươi bảy độ. "
            "Chúc các em học tốt!"
        )
        audio_5, dur_5 = create_voiceover(text_5, 5)

        # Kết luận bên phải với dấu tích MathTex thay cho Unicode
        check_1 = MathTex(r"\checkmark", color=GREEN).scale(0.9)
        ans_1 = VGroup(
            check_1,
            Text("Khoảng cách tối ưu: ", font="Arial", font_size=26),
            MathTex(r"x = 2\text{ m}", color=GREEN_C).scale(0.9),
        ).arrange(RIGHT, buff=0.15)

        check_2 = MathTex(r"\checkmark", color=GREEN).scale(0.9)
        ans_2 = VGroup(
            check_2,
            Text("Góc nhìn lớn nhất: ", font="Arial", font_size=26),
            MathTex(r"\theta_{\max} = \arctan\left(\frac{3}{4}\right)", color=YELLOW).scale(0.85),
        ).arrange(RIGHT, buff=0.15)

        ans_deg = MathTex(r"\approx 36,87^\circ", color=YELLOW).scale(0.95)

        final_group = VGroup(ans_1, ans_2, ans_deg).arrange(
            DOWN, aligned_edge=LEFT, buff=0.35
        ).next_to(title_line, DOWN, buff=0.9).to_edge(RIGHT, buff=0.55)
        ans_deg.shift(RIGHT * 2.2)

        final_box = SurroundingRectangle(final_group, color=GREEN, buff=0.28, corner_radius=0.15)

        # Đưa điểm M về đúng vị trí tối ưu x = 2m
        M_opt = np.array([wall_x + 2.0 * scale, eye_y, 0])

        self.add_sound(audio_5)
        self.play(FadeOut(right_group_4), run_time=0.8)
        self.play(
            dot_M.animate.move_to(M_opt),
            person_body.animate.put_start_and_end_on(
                np.array([M_opt[0], floor_y, 0]), M_opt
            ),
            hm_line.animate.put_start_and_end_on(H_pt, M_opt),
            line_MA.animate.put_start_and_end_on(M_opt, A_pt),
            line_MB.animate.put_start_and_end_on(M_opt, B_pt),
            # Đẩy chữ M sang bên phải điểm M để tách hẳn khỏi nhãn x = 2 m
            lbl_M.animate.next_to(M_opt, RIGHT, buff=0.15),
            lbl_x.animate.become(
                MathTex(r"x = 2\text{ m}", color=GREEN_C).scale(0.58).next_to(
                    Line(H_pt, M_opt), DOWN, buff=0.16
                )
            ),
            FadeOut(angle_alpha, angle_beta, lbl_alpha, lbl_beta, angle_theta, lbl_theta),
            run_time=2.0,
        )

        # Vẽ cung góc tối ưu và đặt nhãn ở khoảng trống bên phải kèm mũi tên chỉ vào
        new_theta = Angle(line_MB, line_MA, radius=0.75, color=ORANGE)
        theta_mid = new_theta.point_from_proportion(0.5)
        opt_lbl = MathTex(r"\theta_{\max} \approx 36,87^\circ", color=ORANGE).scale(0.55).move_to(
            M_opt + RIGHT * 0.95 + UP * 1.15
        )
        opt_arrow = Arrow(
            opt_lbl.get_left() + LEFT * 0.05,
            theta_mid,
            buff=0.08,
            color=ORANGE,
            stroke_width=2.2,
            max_tip_length_to_length_ratio=0.18,
        )

        self.play(Create(new_theta), Create(opt_arrow), Write(opt_lbl), run_time=1.2)
        self.play(Write(ans_1), run_time=1.6)
        self.play(Write(ans_2), Write(ans_deg), Create(final_box), run_time=2.5)
        self.wait_for_audio(dur_5, elapsed=8.1)