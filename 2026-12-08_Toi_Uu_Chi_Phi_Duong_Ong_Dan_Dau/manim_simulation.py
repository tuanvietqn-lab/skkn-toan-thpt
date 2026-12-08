from manim import *
import numpy as np


def make_fraction(numerator_mob, denominator_mob, color=WHITE, buff=0.08):
    """Tạo phân số xếp chồng trực quan không phụ thuộc LaTeX."""
    width = max(numerator_mob.width, denominator_mob.width) + 0.16
    bar = Line(LEFT * width / 2, RIGHT * width / 2, color=color, stroke_width=2)
    numerator_mob.next_to(bar, UP, buff=buff)
    denominator_mob.next_to(bar, DOWN, buff=buff)
    return VGroup(numerator_mob, bar, denominator_mob)


class OilPipelineOptimization(Scene):
    """
    Video minh họa bài toán Toán 12 (GDPT 2018):
    Ứng dụng đạo hàm tối ưu chi phí lắp đặt đường ống dẫn dầu từ giàn khoan về nhà máy.
    Bố cục:
      - Trái: Mô hình thực tế (Giàn khoan A - Biển - Bờ BC - Nhà máy C) + Đồ thị hàm chi phí C(x).
      - Phải: Các bước thiết lập công thức, tính đạo hàm, tìm cực tiểu và kết luận.
    Chạy render:
      manim -pqh manim_simulation.py OilPipelineOptimization
    """

    def construct(self):
        self.camera.background_color = "#0F172A"
        Text.set_default(font="Segoe UI")

        # Tham số bài toán mẫu: h = 6 km, d = 12 km, c1 = 5 tỷ/km, c2 = 3 tỷ/km
        h = 6.0
        d = 12.0
        c1 = 5.0
        c2 = 3.0

        def cost_fn(x):
            return c1 * np.sqrt(x**2 + h**2) + c2 * (d - x)

        # ==================== 1. TIÊU ĐỀ & KHUNG BỐ CỤC ====================
        title = Text(
            "TỐI ƯU CHI PHÍ ĐƯỜNG ỐNG DẪN DẦU",
            font_size=24,
            weight=BOLD,
            color="#38BDF8",
        )
        subtitle = Text(
            "Toán 12 (GDPT 2018) • Ứng dụng đạo hàm",
            font_size=16,
            color="#94A3B8",
        )
        header = VGroup(title, subtitle).arrange(RIGHT, buff=0.55)
        header.to_edge(UP, buff=0.22)
        if header.width > 13.4:
            header.scale_to_fit_width(13.4)

        top_line = Line(LEFT * 6.9, RIGHT * 6.9, color="#334155", stroke_width=1.5).move_to(UP * 3.18)
        mid_line = Line(UP * 3.1, DOWN * 3.75, color="#334155", stroke_width=1.5).move_to(LEFT * 0.15 + DOWN * 0.32)

        self.play(FadeIn(title), FadeIn(subtitle), Create(top_line), Create(mid_line))
        self.wait(1.0)  # Điểm dừng 1: Giới thiệu chủ đề bài toán

        # ==================== 2. MÔ HÌNH BẢN ĐỒ BÊN TRÁI (TRÊN) ====================
        # Tọa độ màn hình cho bản đồ: B tại (-5.9, 0.95), C tại (-1.1, 0.95)
        scale_x = 0.40  # 12 km -> 4.8 đơn vị
        scale_y = 0.27  # 6 km -> 1.62 đơn vị
        b_pos = np.array([-5.9, 0.95, 0.0])
        c_pos = b_pos + np.array([d * scale_x, 0.0, 0.0])
        a_pos = b_pos + np.array([0.0, h * scale_y, 0.0])

        sea_rect = Rectangle(
            width=6.2,
            height=2.05,
            fill_color="#0EA5E9",
            fill_opacity=0.16,
            stroke_color="#1E3A8A",
            stroke_width=1,
        ).move_to(np.array([-3.55, 1.98, 0.0]))

        land_rect = Rectangle(
            width=6.2,
            height=0.42,
            fill_color="#78350F",
            fill_opacity=0.35,
            stroke_width=0,
        ).next_to(sea_rect, DOWN, buff=0)

        coastline = Line(
            np.array([-6.65, 0.95, 0.0]),
            np.array([-0.45, 0.95, 0.0]),
            color="#FBBF24",
            stroke_width=3,
        )

        sea_tag = Text("BIỂN (5 tỷ/km)", font_size=14, color="#38BDF8").move_to(np.array([-1.65, 2.75, 0.0]))
        land_tag = Text("BỜ (3 tỷ/km)", font_size=14, color="#FCD34D").move_to(np.array([-1.65, 0.74, 0.0]))

        ab_dashed = DashedLine(a_pos, b_pos, color="#94A3B8", stroke_width=2)
        h_label = Text("6 km", font_size=15, color="#CBD5E1").next_to(ab_dashed, LEFT, buff=0.08)

        dot_a = Dot(a_pos, color="#38BDF8", radius=0.09)
        lbl_a = Text("A (Giàn khoan)", font_size=15, weight=BOLD, color="#38BDF8").next_to(dot_a, RIGHT, buff=0.1)

        dot_b = Dot(b_pos, color="#E2E8F0", radius=0.07)
        lbl_b = Text("B", font_size=15, color="#E2E8F0").next_to(dot_b, DOWN + LEFT, buff=0.06)

        dot_c = Dot(c_pos, color="#10B981", radius=0.09)
        lbl_c = Text("C (Nhà máy)", font_size=14, weight=BOLD, color="#10B981").next_to(dot_c, UP, buff=0.1).shift(LEFT * 0.2)

        # ValueTracker điều khiển vị trí x = BM
        x_tracker = ValueTracker(2.0)

        def get_m_pos():
            return b_pos + np.array([x_tracker.get_value() * scale_x, 0.0, 0.0])

        dot_m = always_redraw(lambda: Dot(get_m_pos(), color="#F97316", radius=0.09))
        lbl_m = always_redraw(
            lambda: Text("M", font_size=15, weight=BOLD, color="#F97316").next_to(get_m_pos(), DOWN, buff=0.08)
        )
        seg_am = always_redraw(
            lambda: Line(a_pos, get_m_pos(), color="#F97316", stroke_width=4.5)
        )
        seg_mc = always_redraw(
            lambda: Line(get_m_pos(), c_pos, color="#10B981", stroke_width=4.5)
        )

        # Hiển thị thông số động bên dưới bản đồ
        readout_bg = RoundedRectangle(
            corner_radius=0.08,
            width=6.2,
            height=0.44,
            fill_color="#1E293B",
            fill_opacity=0.95,
            stroke_color="#334155",
            stroke_width=1,
        ).move_to(np.array([-3.55, 0.22, 0.0]))

        def build_readout():
            xv = x_tracker.get_value()
            cv = cost_fn(xv)
            grp = VGroup(
                Text("x =", font_size=16, color="#F97316"),
                Text(f"{xv:.2f}", font_size=17, weight=BOLD, color="#F97316"),
                Text("km   |", font_size=15, color="#94A3B8"),
                Text("Tổng C(x) =", font_size=16, color="#38BDF8"),
                Text(f"{cv:.2f}", font_size=17, weight=BOLD, color="#FDE047"),
                Text("tỷ", font_size=15, color="#94A3B8"),
            ).arrange(RIGHT, buff=0.1)
            grp.move_to(readout_bg.get_center())
            return grp

        readout_group = always_redraw(build_readout)

        self.play(
            FadeIn(sea_rect),
            FadeIn(land_rect),
            Create(coastline),
            FadeIn(sea_tag),
            FadeIn(land_tag),
        )
        self.play(
            Create(ab_dashed),
            FadeIn(h_label),
            FadeIn(dot_a, lbl_a, dot_b, lbl_b, dot_c, lbl_c),
        )
        self.play(Create(seg_am), Create(seg_mc), FadeIn(dot_m, lbl_m), FadeIn(readout_bg, readout_group))
        self.wait(1.5)  # Điểm dừng 2: Giải thích đề bài và các đoạn đường ống A->M->C

        # ==================== 3. ĐỒ THỊ HÀM CHI PHÍ BÊN TRÁI (DƯỚI) ====================
        axes = Axes(
            x_range=[0, 13.0, 3],
            y_range=[58, 70, 3],
            x_length=4.9,
            y_length=2.3,
            axis_config={
                "color": "#64748B",
                "stroke_width": 2,
                "include_tip": True,
                "include_numbers": False,
            },
        ).move_to(np.array([-3.6, -1.9, 0.0]))

        tick_labels = VGroup()
        for xv in [0, 4.5, 9, 12]:
            lbl_str = "4.5" if xv == 4.5 else str(int(xv))
            t = Text(lbl_str, font_size=13, color="#CBD5E1" if xv != 4.5 else "#10B981")
            t.next_to(axes.c2p(xv, 58), DOWN, buff=0.1)
            tick_labels.add(t)
        for yv in [60, 63, 66, 69]:
            t = Text(str(yv), font_size=13, color="#CBD5E1" if yv != 60 else "#10B981")
            t.next_to(axes.c2p(0, yv), LEFT, buff=0.1)
            tick_labels.add(t)

        x_ax_lbl = Text("x (km)", font_size=13, color="#94A3B8").next_to(axes.x_axis.get_end(), RIGHT, buff=0.06)
        y_ax_lbl = Text("C(x)", font_size=14, color="#94A3B8").next_to(axes.y_axis.get_end(), RIGHT, buff=0.1)

        cost_curve = axes.plot(cost_fn, x_range=[0, 12], color="#38BDF8", stroke_width=3.5)

        graph_dot = always_redraw(
            lambda: Dot(
                axes.c2p(x_tracker.get_value(), cost_fn(x_tracker.get_value())),
                color="#FDE047",
                radius=0.08,
            )
        )
        graph_v_line = always_redraw(
            lambda: DashedLine(
                axes.c2p(x_tracker.get_value(), 58),
                axes.c2p(x_tracker.get_value(), cost_fn(x_tracker.get_value())),
                color="#FDE047",
                stroke_width=1.5,
            )
        )

        self.play(Create(axes), FadeIn(tick_labels, x_ax_lbl, y_ax_lbl))
        self.play(Create(cost_curve), run_time=1.4)
        self.play(FadeIn(graph_dot), Create(graph_v_line))
        self.wait(1.0)  # Điểm dừng 3: Quan sát đồ thị chi phí C(x)

        # ==================== 4. CÁC BƯỚC BIẾN ĐỔI CÔNG THỨC BÊN PHẢI ====================
        # Bước 1
        step1_title = Text("Bước 1: Đặt ẩn & Điều kiện", font_size=18, weight=BOLD, color="#38BDF8")
        step1_body = Text(
            "Đặt BM = x (km),  0 ≤ x ≤ 12  ⇒  MC = 12 - x",
            font_size=17,
            color=WHITE,
        )
        step1_group = VGroup(step1_title, step1_body).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        step1_group.move_to(np.array([3.3, 2.55, 0.0]), aligned_edge=LEFT)
        step1_group.align_to(np.array([0.2, 0, 0]), LEFT)

        self.play(FadeIn(step1_group, shift=RIGHT * 0.2))
        self.wait(1.5)  # Điểm dừng 4: Giảng bước đặt ẩn và miền xác định [0; 12]

        # Bước 2
        step2_title = Text("Bước 2: Thiết lập hàm chi phí C(x)", font_size=18, weight=BOLD, color="#38BDF8")
        step2_l1 = Text("AM = √(x² + 6²) = √(x² + 36)", font_size=17, color="#CBD5E1")
        step2_l2 = Text("C(x) = 5√(x² + 36) + 3(12 - x)", font_size=19, weight=BOLD, color="#FDE047")
        step2_group = VGroup(step2_title, step2_l1, step2_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        step2_group.next_to(step1_group, DOWN, aligned_edge=LEFT, buff=0.28)

        self.play(FadeIn(step2_group, shift=RIGHT * 0.2))
        # Chạy thử điểm M từ đầu mút 0 -> 12 để học sinh thấy sự biến thiên chi phí
        self.play(x_tracker.animate.set_value(0.0), run_time=1.2)
        self.play(x_tracker.animate.set_value(12.0), run_time=2.2)
        self.wait(1.2)  # Điểm dừng 5: Nhận xét khi M=B (66 tỷ) và M=C (67.08 tỷ)

        # Bước 3
        step3_title = Text("Bước 3: Đạo hàm & Tìm điểm cực trị", font_size=18, weight=BOLD, color="#38BDF8")
        c_prime_lhs = Text("C'(x) =", font_size=18, color=WHITE)
        c_prime_frac = make_fraction(
            Text("5x", font_size=17, color=WHITE),
            Text("√(x² + 36)", font_size=16, color=WHITE),
        )
        c_prime_rhs = Text("- 3 = 0", font_size=18, color=WHITE)
        c_prime_eq = VGroup(c_prime_lhs, c_prime_frac, c_prime_rhs).arrange(RIGHT, buff=0.12)

        solve_l1 = Text("⇔ 5x = 3√(x² + 36)   (với x ≥ 0)", font_size=17, color="#CBD5E1")
        solve_l2 = Text("⇔ 25x² = 9x² + 324  ⇔  16x² = 324", font_size=17, color="#CBD5E1")
        solve_l3 = Text("⇔ x = 4.5 km  ∈ [0; 12]", font_size=19, weight=BOLD, color="#10B981")

        step3_group = VGroup(step3_title, c_prime_eq, solve_l1, solve_l2, solve_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        step3_group.next_to(step2_group, DOWN, aligned_edge=LEFT, buff=0.28)

        self.play(FadeIn(step3_title))
        self.play(FadeIn(c_prime_eq))
        self.wait(1.2)  # Điểm dừng 6: Giảng công thức đạo hàm C'(x)
        self.play(FadeIn(solve_l1), FadeIn(solve_l2))
        self.play(FadeIn(solve_l3))
        # Di chuyển điểm M về đúng vị trí tối ưu x = 4.5
        self.play(x_tracker.animate.set_value(4.5), run_time=1.8)
        self.wait(1.2)  # Điểm dừng 7: Xác định điểm tối ưu x = 4.5 km trên đồ thị

        # Đánh dấu điểm cực tiểu trên đồ thị bên trái
        min_pt = axes.c2p(4.5, 60.0)
        min_dot = Dot(min_pt, color="#10B981", radius=0.1)
        min_h_line = DashedLine(axes.c2p(0, 60.0), min_pt, color="#10B981", stroke_width=1.8)
        min_badge = Text("Min (4.5 ; 60)", font_size=15, weight=BOLD, color="#10B981").next_to(
            min_dot, UP + RIGHT, buff=0.12
        )
        self.play(FadeIn(min_dot), Create(min_h_line), FadeIn(min_badge))

        # Bước 4: So sánh giá trị & Kết luận
        step4_title = Text("Bước 4: So sánh & Kết luận", font_size=18, weight=BOLD, color="#38BDF8")
        compare_txt = Text(
            "C(0) = 66  |  C(4.5) = 60  |  C(12) ≈ 67.08",
            font_size=16,
            color="#CBD5E1",
        )
        result_box = RoundedRectangle(
            corner_radius=0.1,
            width=6.3,
            height=0.72,
            fill_color="#065F46",
            fill_opacity=0.45,
            stroke_color="#10B981",
            stroke_width=2,
        )
        result_txt = Text(
            "Chi phí nhỏ nhất: 60 tỷ đồng khi BM = 4.5 km",
            font_size=17,
            weight=BOLD,
            color="#6EE7B7",
        ).move_to(result_box.get_center())
        result_panel = VGroup(result_box, result_txt)

        step4_group = VGroup(step4_title, compare_txt, result_panel).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        step4_group.next_to(step3_group, DOWN, aligned_edge=LEFT, buff=0.28)

        self.play(FadeIn(step4_title), FadeIn(compare_txt))
        self.play(FadeIn(result_panel), Indicate(min_dot, color="#FDE047"))
        self.wait(2.5)  # Điểm dừng 8: Tổng kết bài toán và nhắc ý phân hóa đầu mút
