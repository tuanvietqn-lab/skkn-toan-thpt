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