import asyncio
import os
import time
import edge_tts
from mutagen.mp3 import MP3
from manim import *

# Cấu hình giọng đọc (Đổi sang "vi-VN-HoaiMyNeural" nếu muốn giọng nữ)
VOICE = "vi-VN-NamMinhNeural"
AUDIO_DIR = "tts_audio"


def create_voiceover(text: str, index: int):
    """Tạo file mp3 bằng edge-tts (có cache, tự động thử lại và dự phòng gTTS)."""
    os.makedirs(AUDIO_DIR, exist_ok=True)
    filepath = os.path.join(AUDIO_DIR, f"scene_{index}.mp3")

    # 1. Dùng lại file cũ nếu đã tải thành công trước đó
    if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
        duration = MP3(filepath).info.length
        return filepath, duration

    async def _generate():
        communicate = edge_tts.Communicate(text, VOICE)
        await communicate.save(filepath)

    # 2. Thử tải bằng edge-tts tối đa 3 lần
    edge_success = False
    for attempt in range(3):
        try:
            asyncio.run(_generate())
            if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                edge_success = True
                break
        except Exception as e:
            print(f"[edge-tts lỗi ở scene_{index}, lần {attempt + 1}/3]: {e}")
            if attempt < 2:
                time.sleep(2)

    # 3. Nếu edge-tts vẫn lỗi, tự động chuyển sang gTTS dự phòng
    if not edge_success:
        print(f"[Chuyển sang gTTS dự phòng cho scene_{index}...]")
        try:
            from gtts import gTTS
            tts = gTTS(text=text, lang="vi", slow=False)
            tts.save(filepath)
        except ImportError:
            raise RuntimeError(
                "edge-tts bị ngắt kết nối và máy chưa cài gTTS dự phòng. "
                "Hãy chạy lệnh: pip install --upgrade edge-tts gtts"
            )

    duration = MP3(filepath).info.length
    return filepath, duration


class CuaSoToiUu(Scene):
    def build_window(self, r_val=1.4, h_val=1.4, stroke_color=WHITE, stroke_width=4):
        """Hàm tiện ích vẽ hình cửa sổ (hình chữ nhật + nửa hình tròn phía trên)."""
        rect = Rectangle(
            width=2 * r_val,
            height=h_val,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
        )
        semi = Arc(
            radius=r_val,
            start_angle=0,
            angle=PI,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
        )
        semi.move_arc_center_to(rect.get_top())
        return VGroup(rect, semi)

    def construct(self):
        # =========================================================
        # SCENE 1: ĐẶT VẤN ĐỀ & MINH HỌA HÌNH HỌC
        # =========================================================
        text_1 = (
            "Chào các em! Hôm nay chúng ta sẽ cùng giải một bài toán tối ưu rất thú vị. "
            "Một chiếc cửa sổ có phía dưới là hình chữ nhật, phía trên là nửa hình tròn. "
            "Biết độ dài toàn bộ mép ngoài sát tường là 10 mét. "
            "Đố các em, ta cần chọn kích thước hình chữ nhật như thế nào để diện tích cửa sổ là lớn nhất?"
        )
        audio_1, dur_1 = create_voiceover(text_1, 1)

        # Nửa trái: Cửa sổ
        win_base = self.build_window(r_val=1.35, h_val=2.0, stroke_color=BLUE_B, stroke_width=4)
        win_base.to_edge(LEFT, buff=1.5).shift(DOWN * 0.2)

        # Đường viền ngoài màu vàng (1 đáy + 2 bên + 1 nửa đường tròn)
        rect_base, semi_base = win_base[0], win_base[1]
        outer_left = Line(rect_base.get_corner(UL), rect_base.get_corner(DL), color=YELLOW, stroke_width=6)
        outer_bottom = Line(rect_base.get_corner(DL), rect_base.get_corner(DR), color=YELLOW, stroke_width=6)
        outer_right = Line(rect_base.get_corner(DR), rect_base.get_corner(UR), color=YELLOW, stroke_width=6)
        outer_arc = semi_base.copy().set_color(YELLOW).set_stroke(width=6)
        outer_border = VGroup(outer_left, outer_bottom, outer_right, outer_arc)

        perim_label = VGroup(
            Text("Mép ngoài = ", font="Arial", font_size=26, color=YELLOW),
            MathTex(r"10\text{ m}", font_size=32, color=YELLOW),
        ).arrange(RIGHT, buff=0.1).next_to(win_base, DOWN, buff=0.45)

        # Nửa phải: Tiêu đề & Tóm tắt
        title = Text("BÀI TOÁN TỐI ƯU CỬA SỔ", font="Arial", font_size=30, color=BLUE_C, weight=BOLD)
        title.to_edge(RIGHT, buff=0.8).to_edge(UP, buff=0.8)

        summary_1 = Text("• Dưới: Hình chữ nhật", font="Arial", font_size=24)
        summary_2 = Text("• Trên: Nửa hình tròn", font="Arial", font_size=24)
        summary_3 = VGroup(
            Text("• Mép ngoài: ", font="Arial", font_size=24),
            MathTex(r"10\text{ m}", font_size=28, color=YELLOW),
        ).arrange(RIGHT, buff=0.1)
        summary_4 = Text("• Tìm kích thước để diện tích MAX", font="Arial", font_size=24, color=GREEN_B)
        summary_group = VGroup(summary_1, summary_2, summary_3, summary_4).arrange(
            DOWN, aligned_edge=LEFT, buff=0.35
        ).next_to(title, DOWN, buff=0.6, aligned_edge=LEFT)

        self.add_sound(audio_1)
        self.play(
            Create(win_base),
            Write(title),
            run_time=2.5,
        )
        self.play(
            Create(outer_border),
            FadeIn(perim_label, shift=UP * 0.2),
            FadeIn(summary_group, shift=LEFT * 0.2),
            run_time=3.0,
        )
        self.wait(max(0, dur_1 - 5.5))

        # =========================================================
        # SCENE 2: GỌI ẨN & BIỂU DIỄN CẠNH THEO BÁN KÍNH
        # =========================================================
        text_2 = (
            "Để bài toán gọn gàng nhất, ta gọi r là bán kính của nửa hình tròn phía trên. "
            "Khi đó chiều rộng hình chữ nhật chính là đường kính, bằng hai r. "
            "Gọi h là chiều cao hình chữ nhật. "
            "Vì mép ngoài gồm một cạnh đáy, hai cạnh bên và một nửa đường tròn nên ta có: "
            "hai r cộng hai h cộng pi r bằng 10. "
            "Từ đây, ta rút được hai h bằng 10 trừ đi r nhân mở ngoặc pi cộng hai đóng ngoặc."
        )
        audio_2, dur_2 = create_voiceover(text_2, 2)

        # Thêm ký hiệu r, 2r, h, pi*r vào cửa sổ
        center_semi = rect_base.get_top()
        radius_line = DashedLine(center_semi, rect_base.get_corner(UR), color=RED_B, stroke_width=4)
        label_r = MathTex(r"r", font_size=30, color=RED_B).next_to(radius_line, UP, buff=0.1)

        brace_width = Brace(rect_base, DOWN, color=GREEN_B)
        label_2r = MathTex(r"2r", font_size=30, color=GREEN_B).next_to(brace_width, DOWN, buff=0.1)

        brace_height = Brace(rect_base, LEFT, color=ORANGE)
        label_h = MathTex(r"h", font_size=30, color=ORANGE).next_to(brace_height, LEFT, buff=0.1)

        label_arc = MathTex(r"\pi r", font_size=30, color=YELLOW).next_to(semi_base, UP, buff=0.15)
        geo_labels = VGroup(radius_line, label_r, brace_width, label_2r, brace_height, label_h, label_arc)

        # Công thức bên phải
        eq_2_1 = MathTex(r"2r + 2h + \pi r = 10", font_size=34)
        eq_2_2 = MathTex(r"\Rightarrow 2h = 10 - r(\pi + 2)", font_size=34, color=YELLOW)
        cond_text = VGroup(
            Text("Điều kiện: ", font="Arial", font_size=24, color=BLUE_B),
            MathTex(r"0 < r < \frac{10}{\pi + 2}", font_size=30, color=BLUE_B),
        ).arrange(RIGHT, buff=0.15)

        right_s2 = VGroup(eq_2_1, eq_2_2, cond_text).arrange(
            DOWN, aligned_edge=LEFT, buff=0.45
        ).move_to(RIGHT * 2.6 + DOWN * 0.2)

        self.add_sound(audio_2)
        self.play(
            FadeOut(summary_group),
            FadeOut(perim_label),
            Create(geo_labels),
            run_time=2.5,
        )
        self.play(Write(eq_2_1), run_time=2.0)
        self.play(Write(eq_2_2), run_time=2.0)
        self.play(FadeIn(cond_text, shift=UP * 0.2), run_time=1.5)
        self.wait(max(0, dur_2 - 8.0))

        # =========================================================
        # SCENE 3: LẬP HÀM SỐ DIỆN TÍCH S(r)
        # =========================================================
        text_3 = (
            "Bây giờ, ta tính tổng diện tích S của cửa sổ, bằng diện tích hình chữ nhật cộng diện tích nửa hình tròn. "
            "Thay biểu thức hai h vừa tìm được vào và rút gọn, "
            "ta thu được hàm số bậc hai: S theo r bằng 10 r trừ đi pi cộng 4 phần 2 nhân r bình phương."
        )
        audio_3, dur_3 = create_voiceover(text_3, 3)

        # Tô màu 2 phần diện tích
        fill_rect = rect_base.copy().set_fill(BLUE_C, opacity=0.35).set_stroke(width=0)
        fill_semi = Sector(
            radius=1.35,
            start_angle=0,
            angle=PI,
            arc_center=rect_base.get_top(),
            fill_color=ORANGE,
            fill_opacity=0.35,
            stroke_width=0,
        )
        area_rect_lbl = MathTex(r"2rh", font_size=30, color=WHITE).move_to(rect_base.get_center())
        area_semi_lbl = MathTex(r"\frac{1}{2}\pi r^2", font_size=26, color=WHITE).move_to(
            rect_base.get_top() + UP * 0.55
        )
        fills = VGroup(fill_rect, fill_semi, area_rect_lbl, area_semi_lbl)

        # Công thức bên phải (Sắp xếp xong mới tạo khung box_s3 để không bị lệch)
        s3_title = Text("Hàm số diện tích S(r):", font="Arial", font_size=26, color=GREEN_B)
        eq_3_1 = MathTex(r"S(r) = 2rh + \frac{1}{2}\pi r^2", font_size=32)
        eq_3_2 = MathTex(r"= r\left[10 - r(\pi + 2)\right] + \frac{\pi}{2}r^2", font_size=30)
        eq_3_3 = MathTex(r"S(r) = 10r - \frac{\pi + 4}{2}r^2", font_size=34, color=YELLOW)

        right_s3 = VGroup(s3_title, eq_3_1, eq_3_2, eq_3_3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.38
        ).move_to(RIGHT * 2.6 + DOWN * 0.2)
        box_s3 = SurroundingRectangle(eq_3_3, color=YELLOW, buff=0.18)

        self.add_sound(audio_3)
        self.play(
            FadeOut(right_s2),
            FadeIn(fills),
            run_time=2.0,
        )
        self.play(Write(s3_title), Write(eq_3_1), run_time=2.0)
        self.play(Write(eq_3_2), run_time=2.0)
        self.play(Write(eq_3_3), Create(box_s3), run_time=2.0)
        self.wait(max(0, dur_3 - 8.0))

        # =========================================================
        # SCENE 4: TÌM CỰC ĐẠI BẰNG ĐẠO HÀM
        # =========================================================
        text_4 = (
            "Để tìm giá trị lớn nhất, ta lấy đạo hàm S phẩy theo r, "
            "bằng 10 trừ đi mở ngoặc pi cộng 4 đóng ngoặc nhân r. "
            "Cho S phẩy bằng 0, ta tìm được r bằng 10 chia cho pi cộng 4. "
            "Giá trị này hoàn toàn thỏa mãn điều kiện ban đầu. "
            "Nhìn vào đồ thị parabol úp xuống, ta thấy ngay đây chính là điểm cao nhất, tức là diện tích đạt cực đại."
        )
        audio_4, dur_4 = create_voiceover(text_4, 4)

        # Vẽ đồ thị parabol S(r) ở nửa trái
        axes = Axes(
            x_range=[0, 2.3, 0.5],
            y_range=[0, 8.5, 2],
            x_length=5.2,
            y_length=4.0,
            axis_config={"include_tip": True, "color": GREY_B},
        ).to_edge(LEFT, buff=0.55).shift(DOWN * 0.3)

        axis_labels = axes.get_axis_labels(
            x_label=MathTex("r", font_size=26),
            y_label=MathTex("S", font_size=26),
        )
        parabola = axes.plot(
            lambda r: 10 * r - ((PI + 4) / 2) * r**2,
            x_range=[0, 10 / (PI + 2) + 0.05],
            color=BLUE_C,
            stroke_width=4,
        )
        r_opt = 10 / (PI + 4)
        s_opt = 10 * r_opt - ((PI + 4) / 2) * r_opt**2
        max_dot = Dot(axes.c2p(r_opt, s_opt), color=YELLOW, radius=0.09)
        dashed_v = axes.get_vertical_line(axes.c2p(r_opt, s_opt), color=YELLOW)
        lbl_max = MathTex(r"r = \frac{10}{\pi + 4}", font_size=24, color=YELLOW).next_to(
            axes.c2p(r_opt, 0), DOWN, buff=0.15
        )
        lbl_s_max = Text("Cực đại", font="Arial", font_size=22, color=YELLOW).next_to(max_dot, UP, buff=0.15)
        graph_group = VGroup(axes, axis_labels, parabola, dashed_v, max_dot, lbl_max, lbl_s_max)

        # Đạo hàm bên phải (căn mép phải hợp lý)
        s4_title = Text("Tìm giá trị lớn nhất:", font="Arial", font_size=26, color=GREEN_B)
        eq_4_1 = MathTex(r"S'(r) = 10 - (\pi + 4)r = 0", font_size=31)
        eq_4_2 = MathTex(r"\Leftrightarrow r = \frac{10}{\pi + 4} \approx 1{,}40", font_size=33, color=YELLOW)
        check_line = VGroup(
            MathTex(r"\checkmark", color=GREEN, font_size=34),
            Text(" Thỏa mãn điều kiện", font="Arial", font_size=24, color=GREEN_B),
        ).arrange(RIGHT, buff=0.1)

        right_s4 = VGroup(s4_title, eq_4_1, eq_4_2, check_line).arrange(
            DOWN, aligned_edge=LEFT, buff=0.4
        ).to_edge(RIGHT, buff=0.8).shift(DOWN * 0.2)

        self.add_sound(audio_4)
        self.play(
            FadeOut(win_base),
            FadeOut(outer_border),
            FadeOut(geo_labels),
            FadeOut(fills),
            FadeOut(right_s3),
            FadeOut(box_s3),
            Create(axes),
            Write(axis_labels),
            run_time=2.0,
        )
        self.play(Write(s4_title), Write(eq_4_1), run_time=2.0)
        self.play(Write(eq_4_2), FadeIn(check_line), run_time=2.0)
        self.play(
            Create(parabola),
            Create(dashed_v),
            FadeIn(max_dot),
            Write(lbl_max),
            Write(lbl_s_max),
            run_time=2.5,
        )
        self.wait(max(0, dur_4 - 8.5))

        # =========================================================
        # SCENE 5: TÍNH KÍCH THƯỚC & KẾT LUẬN
        # =========================================================
        text_5 = (
            "Cuối cùng, ta tính các kích thước của hình chữ nhật. "
            "Chiều rộng bằng hai r, xấp xỉ 2 phẩy 80 mét. "
            "Thay r vào biểu thức tính h, ta thấy thật bất ngờ: "
            "chiều cao h cũng đúng bằng r, xấp xỉ 1 phẩy 40 mét. "
            "Vậy để cửa sổ đón nhiều ánh sáng nhất, ta chỉ cần làm chiều rộng gấp đôi chiều cao. "
            "Chúc các em học tốt!"
        )
        audio_5, dur_5 = create_voiceover(text_5, 5)

        # Thu gọn nhẹ cửa sổ bên trái để nhường không gian cho bảng kết luận
        win_opt = self.build_window(r_val=1.4, h_val=1.4, stroke_color=GREEN_B, stroke_width=5)
        win_opt.to_edge(LEFT, buff=1.5).shift(DOWN * 0.3)
        rect_opt = win_opt[0]
        rect_opt.set_fill(GREEN_B, opacity=0.2)
        win_opt[1].set_fill(GREEN_B, opacity=0.2)

        brace_w_opt = Brace(rect_opt, DOWN, color=YELLOW)
        lbl_w_opt = MathTex(r"2{,}80\text{ m}", font_size=28, color=YELLOW).next_to(brace_w_opt, DOWN, buff=0.1)
        brace_h_opt = Brace(rect_opt, LEFT, color=YELLOW)
        lbl_h_opt = MathTex(r"1{,}40\text{ m}", font_size=28, color=YELLOW).next_to(brace_h_opt, LEFT, buff=0.1)

        # Bảng kết luận bên phải (tự căn lề phải để không bao giờ tràn màn hình)
        ans_title = Text("KẾT LUẬN ĐÁP SỐ", font="Arial", font_size=26, color=YELLOW, weight=BOLD)
        ans_1 = VGroup(
            Text("• Chiều rộng: ", font="Arial", font_size=24),
            MathTex(r"2r \approx 2{,}80\text{ m}", font_size=30, color=GREEN_B),
        ).arrange(RIGHT, buff=0.1)
        ans_2 = VGroup(
            Text("• Chiều cao: ", font="Arial", font_size=24),
            MathTex(r"h = r \approx 1{,}40\text{ m}", font_size=30, color=GREEN_B),
        ).arrange(RIGHT, buff=0.1)
        ans_note = Text("Mẹo nhớ: Chiều rộng = 2 × Chiều cao", font="Arial", font_size=20, color=BLUE_B)

        ans_content = VGroup(ans_title, ans_1, ans_2, ans_note).arrange(
            DOWN, aligned_edge=LEFT, buff=0.35
        ).to_edge(RIGHT, buff=0.75).shift(DOWN * 0.25)
        ans_box = SurroundingRectangle(ans_content, color=YELLOW, buff=0.28, corner_radius=0.15)

        self.add_sound(audio_5)
        self.play(
            FadeOut(graph_group),
            FadeOut(right_s4),
            Create(win_opt),
            Create(brace_w_opt),
            Write(lbl_w_opt),
            Create(brace_h_opt),
            Write(lbl_h_opt),
            run_time=2.5,
        )
        self.play(
            FadeIn(ans_content, shift=LEFT * 0.3),
            Create(ans_box),
            run_time=2.5,
        )
        self.wait(max(0, dur_5 - 5.0))