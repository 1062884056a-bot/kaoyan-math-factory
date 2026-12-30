"""
GS-09-02: 直角坐标定限与交换积分次序（一招穿线不漏块）
兼容 Windows + Manim Community v0.22+ | light_v2 浅色护眼视觉规范
对应分镜：storyboards/gs09_02_cartesian_swap_revised.json
"""

import platform
import numpy as np
from manim import *

CN_FONT = "Microsoft YaHei" if platform.system() == "Windows" else "PingFang SC"

# 统一浅色护眼视觉规范 (light_v2)
BG_COLOR = "#F4F7FB"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
GRID_COLOR = "#CBD5E1"
AXIS_COLOR = "#334155"

COLOR_BLUE = "#0EA5E9"     # 主蓝 / X 型竖穿 / 块 D1
COLOR_GREEN = "#10B981"    # 翠绿 / Y 型横穿 / 块 D2
COLOR_AMBER = "#F59E0B"    # 琥珀橙 / 提问高亮 / 交点 / 核心因子
COLOR_RED = "#F43F5E"      # 珊瑚红 / 卡死警示 / 越界
COLOR_PURPLE = "#7C3AED"   # 紫 / 区域边界线 / 穿入穿出点
COLOR_WHITE = "#FFFFFF"


def make_pill(mob, bg=COLOR_WHITE, border=GRID_COLOR, pad_x=0.2, pad_y=0.12):
    box = RoundedRectangle(
        corner_radius=0.14,
        width=mob.width + pad_x * 2,
        height=mob.height + pad_y * 2,
        fill_color=bg,
        fill_opacity=0.95,
        stroke_color=border,
        stroke_width=1.8,
    )
    box.move_to(mob)
    return VGroup(box, mob)


def make_header(text_str):
    t = Text(text_str, font=CN_FONT, font_size=28, color=TEXT_DARK, weight=BOLD)
    t.to_edge(UP, buff=0.32)
    return t


def make_triangle_roof(opacity=0.55, color=COLOR_BLUE):
    """底面 0 <= x <= y <= 1, 顶面 z = exp(y^2) (纵向缩放 0.72 以便构图美观)"""
    scale_z = 0.72
    s_xy = 2.6  # 放大 x, y 便于 3D 观看

    def roof_pt(u, v):
        # 参数化三角形：y = u in [0,1], x = v*u (v in [0,1])
        x = v * u
        y = u
        z = np.exp(y * y) * scale_z
        return np.array([x * s_xy, y * s_xy, z])

    def wall_x0_pt(u, v):
        # x = 0, y = u, z = v * exp(u^2)
        return np.array([0.0, u * s_xy, v * np.exp(u * u) * scale_z])

    def wall_diag_pt(u, v):
        # y = x = u, z = v * exp(u^2)
        return np.array([u * s_xy, u * s_xy, v * np.exp(u * u) * scale_z])

    def wall_y1_pt(u, v):
        # y = 1, x = u, z = v * exp(1)
        return np.array([u * s_xy, 1.0 * s_xy, v * np.exp(1.0) * scale_z])

    kw = dict(fill_color=color, fill_opacity=opacity, checkerboard_colors=[color, color], stroke_width=0)
    roof = Surface(roof_pt, u_range=[0.0, 1.0], v_range=[0.0, 1.0], resolution=(14, 10), **kw)
    w1 = Surface(wall_x0_pt, u_range=[0.0, 1.0], v_range=[0.0, 1.0], resolution=(12, 6), **kw)
    w2 = Surface(wall_diag_pt, u_range=[0.0, 1.0], v_range=[0.0, 1.0], resolution=(12, 6), **kw)
    w3 = Surface(wall_y1_pt, u_range=[0.0, 1.0], v_range=[0.0, 1.0], resolution=(10, 6), **kw)

    base = Polygon(
        [0, 0, 0], [0, s_xy, 0], [s_xy, s_xy, 0],
        fill_color=color, fill_opacity=opacity * 0.65,
        stroke_color=COLOR_PURPLE, stroke_width=2.5,
    )
    edges = VGroup(
        Line3D([0, 0, 0], [0, 0, scale_z], thickness=0.015, color=TEXT_DARK),
        Line3D([0, s_xy, 0], [0, s_xy, np.exp(1) * scale_z], thickness=0.015, color=TEXT_DARK),
        Line3D([s_xy, s_xy, 0], [s_xy, s_xy, np.exp(1) * scale_z], thickness=0.015, color=TEXT_DARK),
    )
    return VGroup(base, roof, w1, w2, w3, edges), s_xy, scale_z


class S1ExamTrap(ThreeDScene):
    """分镜 1：卡壳现场 — 曲顶柱体沿固定 x 切片撞墙"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=62 * DEGREES, theta=-48 * DEGREES, zoom=0.82)

        axes = ThreeDAxes(
            x_range=[-0.2, 3.2, 1], y_range=[-0.2, 3.2, 1], z_range=[0, 2.6, 1],
            x_length=3.4, y_length=3.4, z_length=2.6,
            axis_config={"color": AXIS_COLOR, "stroke_width": 1.8, "stroke_opacity": 0.45, "include_tip": True},
        )
        lbl_x = MathTex("x", color=TEXT_MUTED).scale(0.75).move_to([3.4, 0, 0])
        lbl_y = MathTex("y", color=TEXT_MUTED).scale(0.75).move_to([0, 3.4, 0])
        lbl_z = MathTex("z", color=TEXT_MUTED).scale(0.75).move_to([0, 0, 2.85])

        solid, s_xy, scale_z = make_triangle_roof(opacity=0.52, color=COLOR_BLUE)
        solid.move_to([0.9, 0.9, 0.8], aligned_edge=np.array([-1, -1, -1]))
        # 让坐标系与曲顶柱体保持原点对齐
        offset = np.array([-1.1, -1.1, -0.7])
        axes.shift(offset)
        lbl_x.shift(offset)
        lbl_y.shift(offset)
        lbl_z.shift(offset)
        solid.move_to(offset, aligned_edge=np.array([-1, -1, -1]))
        self.add(axes, lbl_x, lbl_y, lbl_z)

        header = make_header("卡壳现场：这层积分根本算不动！")
        main_eq = make_pill(
            MathTex(r"\int_0^1 dx \int_x^1 e^{y^2}\,dy", font_size=34, color=TEXT_DARK),
            border=COLOR_BLUE, bg=COLOR_WHITE,
        ).next_to(header, DOWN, buff=0.22)

        trap_card = make_pill(
            VGroup(
                MathTex(r"\int e^{y^2}\,dy = ?", font_size=28, color=COLOR_RED),
                Text("原函数非初等函数，硬算卡死！", font=CN_FONT, font_size=18, color=COLOR_RED, weight=BOLD),
            ).arrange(DOWN, buff=0.1),
            border=COLOR_RED, bg="#FFF1F2",
        ).to_corner(UL, buff=0.4).shift(DOWN * 1.15)

        ask_card = make_pill(
            Text("体积不变，\n能否换方向切？", font=CN_FONT, font_size=20, color="#B45309", weight=BOLD, line_spacing=1.25),
            border=COLOR_AMBER, bg="#FFFBEB",
        ).to_corner(UR, buff=0.4).shift(DOWN * 1.15)

        self.add_fixed_in_frame_mobjects(header, main_eq, trap_card, ask_card)
        self.remove(trap_card, ask_card)

        self.play(Write(header), FadeIn(main_eq), FadeIn(solid), run_time=1.8)
        self.begin_ambient_camera_rotation(rate=0.11)
        self.wait(2.5)

        # 竖直切片滑入，标出红色警示
        slice_plane = Polygon(
            offset + np.array([0.5 * s_xy, 0.5 * s_xy, 0]),
            offset + np.array([0.5 * s_xy, 1.0 * s_xy, 0]),
            offset + np.array([0.5 * s_xy, 1.0 * s_xy, np.exp(1.0) * scale_z]),
            offset + np.array([0.5 * s_xy, 0.5 * s_xy, np.exp(0.25) * scale_z]),
            fill_color=COLOR_RED, fill_opacity=0.65, stroke_color=COLOR_RED, stroke_width=3,
        )
        self.play(FadeIn(slice_plane), FadeIn(trap_card, shift=RIGHT * 0.2), run_time=1.8)
        self.wait(3.2)

        self.play(FadeIn(ask_card, shift=LEFT * 0.2), run_time=1.5)
        self.wait(4.5)
        self.stop_ambient_camera_rotation()


class S2Signals(ThreeDScene):
    """分镜 2：俯视降维 — 读出暗号、前提与三角形不等式"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES, zoom=0.84)

        header = make_header("俯视降维：读出暗号与区域不等式")
        top_eq = make_pill(
            MathTex(r"\int_a^b dx \int_{\varphi_1(x)}^{\varphi_2(x)} f\,dy \;=\; \int_c^d dy \int_{\psi_1(y)}^{\psi_2(y)} f\,dx", font_size=26, color=TEXT_DARK),
            border=GRID_COLOR, bg=COLOR_WHITE,
        ).next_to(header, DOWN, buff=0.18)
        self.add_fixed_in_frame_mobjects(header, top_eq)

        # 3D 预览淡出过渡到 2D 俯视草图
        solid, s_xy, _ = make_triangle_roof(opacity=0.35, color=COLOR_BLUE)
        solid.move_to(np.array([-1.2, -0.9, -0.6]), aligned_edge=np.array([-1, -1, -1]))
        self.add(solid)

        sig_card = make_pill(
            VGroup(
                Text("暗号 1：内层对当前变量积不出", font=CN_FONT, font_size=17, color="#B45309", weight=BOLD),
                MathTex(r"\frac{\sin x}{x},\ \frac{\sin y}{y},\ e^{y^2}", font_size=22, color=TEXT_DARK),
                Text("暗号 2：题干要求换序", font=CN_FONT, font_size=17, color="#B45309", weight=BOLD),
            ).arrange(DOWN, buff=0.1, aligned_edge=LEFT),
            border=COLOR_AMBER, bg="#FFFBEB",
        ).to_corner(UL, buff=0.35).shift(DOWN * 1.4)

        cond_card = make_pill(
            VGroup(
                Text("前提：连续，且下限不大于上限", font=CN_FONT, font_size=17, color=COLOR_RED, weight=BOLD),
                MathTex(r"\int_b^a g(t)\,dt = -\int_a^b g(t)\,dt", font_size=22, color=TEXT_DARK),
            ).arrange(DOWN, buff=0.1, aligned_edge=LEFT),
            border=COLOR_RED, bg="#FFF1F2",
        ).to_corner(UR, buff=0.35).shift(DOWN * 1.4)

        ineq_card = make_pill(
            VGroup(
                MathTex(r"0 \le x \le 1,\quad x \le y \le 1", font_size=22, color=COLOR_PURPLE),
                Text("三线：y=x、y=1、x=0", font=CN_FONT, font_size=17, color=TEXT_DARK),
            ).arrange(DOWN, buff=0.08, aligned_edge=LEFT),
            border=COLOR_PURPLE, bg=COLOR_WHITE,
        ).next_to(cond_card, DOWN, buff=0.18, aligned_edge=RIGHT)

        self.add_fixed_in_frame_mobjects(sig_card, cond_card, ineq_card)
        self.remove(cond_card, ineq_card)

        self.play(Write(header), FadeIn(top_eq), FadeIn(sig_card), run_time=1.8)
        self.wait(2.2)

        # 平滑压至正俯视图
        self.play(FadeIn(cond_card), run_time=1.4)
        self.move_camera(phi=0 * DEGREES, theta=-90 * DEGREES, zoom=0.95, run_time=2.2)
        self.play(solid.animate.set_opacity(0.1), run_time=1.0)

        # 绘制清晰 2D 三角形草图（居中略偏下但远离字幕区）
        p0 = np.array([-1.0, -1.1, 0])
        p1 = np.array([-1.0, 1.1, 0])
        p2 = np.array([1.2, 1.1, 0])

        tri_fill = Polygon(p0, p1, p2, fill_color=COLOR_BLUE, fill_opacity=0.22, stroke_width=0)
        b_left = Line(p0, p1, color=COLOR_PURPLE, stroke_width=4.5)
        b_top = Line(p1, p2, color=COLOR_PURPLE, stroke_width=4.5)
        b_diag = Line(p0, p2, color=COLOR_PURPLE, stroke_width=4.5)

        dots = VGroup(
            Dot(p0, color=COLOR_PURPLE, radius=0.08),
            Dot(p1, color=COLOR_PURPLE, radius=0.08),
            Dot(p2, color=COLOR_PURPLE, radius=0.08),
        )
        pt_labels = VGroup(
            MathTex("(0,0)", font_size=22, color=TEXT_DARK).next_to(p0, DOWN, buff=0.12),
            MathTex("(0,1)", font_size=22, color=TEXT_DARK).next_to(p1, LEFT, buff=0.12),
            MathTex("(1,1)", font_size=22, color=TEXT_DARK).next_to(p2, RIGHT, buff=0.12),
        )
        d_lbl = MathTex("D", font_size=34, color=COLOR_BLUE).move_to(np.array([-0.25, 0.35, 0]))
        sketch = VGroup(tri_fill, b_left, b_top, b_diag, dots, pt_labels, d_lbl)
        self.add_fixed_in_frame_mobjects(sketch)

        self.play(
            FadeIn(ineq_card),
            Create(b_left), Create(b_top), Create(b_diag),
            FadeIn(tri_fill), FadeIn(dots), FadeIn(pt_labels), FadeIn(d_lbl),
            run_time=2.5,
        )
        self.wait(4.5)


class S3BranchCompare(ThreeDScene):
    """分镜 3：双路对比 — 竖穿 X 型撞墙 vs 横穿 Y 型秒解"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES, zoom=0.92)

        header = make_header("双路对比：竖穿撞墙 vs 横穿秒解")
        self.add_fixed_in_frame_mobjects(header)

        # 三角形区域
        p0 = np.array([-1.3, -1.15, 0])
        p1 = np.array([-1.3, 1.05, 0])
        p2 = np.array([0.9, 1.05, 0])

        tri_fill = Polygon(p0, p1, p2, fill_color=COLOR_BLUE, fill_opacity=0.18, stroke_color=COLOR_PURPLE, stroke_width=3.5)
        lbl_y1 = MathTex("y=1", font_size=22, color=COLOR_PURPLE).next_to(p1, UP, buff=0.12).shift(RIGHT * 1.1)
        lbl_yx = MathTex("y=x", font_size=22, color=COLOR_PURPLE).move_to(np.array([0.15, -0.25, 0]))
        lbl_x0 = MathTex("x=0", font_size=22, color=COLOR_PURPLE).next_to(p0, LEFT, buff=0.12).shift(UP * 1.1)
        region = VGroup(tri_fill, lbl_y1, lbl_yx, lbl_x0)

        # 路径 A（竖穿）
        ray_a = Arrow(np.array([-0.4, -1.25, 0]), np.array([-0.4, 1.35, 0]), color=COLOR_BLUE, stroke_width=5, buff=0)
        card_a = make_pill(
            VGroup(
                Text("路径 A（竖穿 X 型）：红灯撞墙", font=CN_FONT, font_size=18, color=COLOR_RED, weight=BOLD),
                MathTex(r"\int e^{y^2}\,dy\ \times", font_size=24, color=COLOR_RED),
            ).arrange(DOWN, buff=0.08, aligned_edge=LEFT),
            border=COLOR_RED, bg="#FFF1F2",
        ).to_corner(UL, buff=0.35).shift(DOWN * 0.95)

        self.add_fixed_in_frame_mobjects(region, ray_a, card_a)
        self.remove(ray_a, card_a)

        self.play(Write(header), FadeIn(region), run_time=1.4)
        self.play(GrowArrow(ray_a), FadeIn(card_a), run_time=1.8)
        self.wait(2.5)

        # 路径 A 淡化
        self.play(ray_a.animate.set_opacity(0.18), card_a.animate.set_opacity(0.42), run_time=1.0)

        # 路径 B（横穿）
        ray_b = Arrow(np.array([-1.65, 0.25, 0]), np.array([0.45, 0.25, 0]), color=COLOR_GREEN, stroke_width=6, buff=0)
        dot_in = Dot(np.array([-1.3, 0.25, 0]), color=COLOR_PURPLE, radius=0.09)
        dot_out = Dot(np.array([0.1, 0.25, 0]), color=COLOR_PURPLE, radius=0.09)

        card_b = make_pill(
            VGroup(
                Text("路径 B（横穿 Y 型）：绿灯秒过", font=CN_FONT, font_size=18, color="#047857", weight=BOLD),
                Text("先穿为下限，后穿为上限", font=CN_FONT, font_size=17, color=TEXT_MUTED),
            ).arrange(DOWN, buff=0.08, aligned_edge=LEFT),
            border=COLOR_GREEN, bg="#ECFDF5",
        ).next_to(card_a, DOWN, buff=0.2, aligned_edge=LEFT)

        eq_b = make_pill(
            VGroup(
                MathTex(r"\int_0^1 dy \int_0^y e^{y^2}\,dx", font_size=24, color=TEXT_DARK),
                MathTex(r"= \int_0^1 ", r"y", r"\,e^{y^2}\,dy", font_size=26, color=TEXT_DARK),
                MathTex(r"= \frac{1}{2}\int_0^1 e^{y^2}\,d(y^2) = \frac{e-1}{2}", font_size=24, color="#047857"),
            ).arrange(DOWN, buff=0.14, aligned_edge=LEFT),
            border=COLOR_AMBER, bg="#FFFBEB",
        ).to_corner(UR, buff=0.35).shift(DOWN * 0.95)
        eq_b[1][1][1].set_color(COLOR_AMBER)

        self.add_fixed_in_frame_mobjects(ray_b, dot_in, dot_out, card_b, eq_b)
        self.remove(eq_b)
        self.play(GrowArrow(ray_b), FadeIn(dot_in), FadeIn(dot_out), FadeIn(card_b), run_time=2.0)

        # 上下扫描展示穿线
        self.play(
            ray_b.animate.shift(UP * 0.45),
            dot_in.animate.shift(UP * 0.45),
            dot_out.animate.shift(np.array([0.45, 0.45, 0])),
            run_time=1.8,
        )
        self.play(FadeIn(eq_b, shift=LEFT * 0.2), run_time=2.0)
        self.wait(4.5)


class S4PaperSteps(ThreeDScene):
    """分镜 4：进阶避坑 — 遇折点 (1,1) 劈成 D1 + D2 两块"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES, zoom=0.88)

        header = make_header("进阶避坑：遇折点劈两块不漏算")
        top_eq = make_pill(
            MathTex(r"\int_0^1 dy \int_{y^2}^{2-y} f\,dx = \int_0^1 dx \int_0^{\sqrt{x}} f\,dy + \int_1^2 dx \int_0^{2-x} f\,dy", font_size=23, color=TEXT_DARK),
            border=COLOR_BLUE, bg=COLOR_WHITE,
        ).next_to(header, DOWN, buff=0.16)
        self.add_fixed_in_frame_mobjects(header, top_eq)

        # 坐标系原点放左下居中
        orig = np.array([-1.2, -0.95, 0])
        sx, sy = 1.65, 1.65

        def pt(x, y):
            return orig + np.array([x * sx, y * sy, 0])

        # 曲线边界
        curve_left = ParametricFunction(lambda t: pt(t, np.sqrt(t)), t_range=[0, 1], color=COLOR_PURPLE, stroke_width=4.5)
        curve_ext = DashedVMobject(ParametricFunction(lambda t: pt(t, np.sqrt(t)), t_range=[1, 2], color=COLOR_RED, stroke_width=3.0), num_dashes=10)
        line_right = Line(pt(1, 1), pt(2, 0), color=COLOR_PURPLE, stroke_width=4.5)
        line_base = Line(pt(0, 0), pt(2, 0), color=AXIS_COLOR, stroke_width=3.5)
        split_line = DashedLine(pt(1, 0), pt(1, 1), color=COLOR_AMBER, stroke_width=4.0)

        dot_corner = Dot(pt(1, 1), color=COLOR_AMBER, radius=0.1)
        lbl_corner = MathTex("(1,1)", font_size=22, color="#B45309").next_to(dot_corner, UP, buff=0.12)

        # D1 与 D2 填充
        d1_pts = [pt(x, np.sqrt(x)) for x in np.linspace(0, 1, 20)] + [pt(1, 0), pt(0, 0)]
        d1_fill = Polygon(*d1_pts, fill_color=COLOR_BLUE, fill_opacity=0.28, stroke_width=0)
        d2_fill = Polygon(pt(1, 0), pt(1, 1), pt(2, 0), fill_color=COLOR_GREEN, fill_opacity=0.28, stroke_width=0)

        lbl_d1 = MathTex("D_1", font_size=28, color="#0369A1").move_to(pt(0.6, 0.35))
        lbl_d2 = MathTex("D_2", font_size=28, color="#047857").move_to(pt(1.32, 0.3))

        # 越界警示区域 (x in [1,2], 2-x <= y <= sqrt(x))
        over_pts = [pt(x, np.sqrt(x)) for x in np.linspace(1, 2, 14)] + [pt(2, 0), pt(1, 1)]
        over_fill = Polygon(*over_pts, fill_color=COLOR_RED, fill_opacity=0.35, stroke_width=0)

        steps_card = make_pill(
            VGroup(
                Text("步 1：反写不等式", font=CN_FONT, font_size=17, color=TEXT_DARK, weight=BOLD),
                Text("步 2：画图求交点 (1,1)", font=CN_FONT, font_size=17, color="#B45309", weight=BOLD),
                Text("步 3：换向穿线，出口变就拆", font=CN_FONT, font_size=17, color="#0369A1", weight=BOLD),
            ).arrange(DOWN, buff=0.1, aligned_edge=LEFT),
            border=GRID_COLOR, bg=COLOR_WHITE,
        ).to_corner(UL, buff=0.32).shift(DOWN * 1.4)

        check_card = make_pill(
            VGroup(
                Text("面积自检", font=CN_FONT, font_size=17, color="#047857", weight=BOLD),
                MathTex(r"y^2 = 2-y \Rightarrow (1,1)", font_size=20, color=TEXT_DARK),
                MathTex(r"\frac{7}{6} = \frac{2}{3} + \frac{1}{2}", font_size=23, color="#047857"),
            ).arrange(DOWN, buff=0.08, aligned_edge=LEFT),
            border=COLOR_GREEN, bg="#ECFDF5",
        ).to_corner(UR, buff=0.32).shift(DOWN * 1.4)

        warn_pill = make_pill(
            Text("越界：x>1 仍用根号上限！", font=CN_FONT, font_size=17, color=COLOR_RED, weight=BOLD),
            border=COLOR_RED, bg="#FFF1F2",
        ).next_to(steps_card, DOWN, buff=0.16, aligned_edge=LEFT)

        self.add_fixed_in_frame_mobjects(
            line_base, curve_left, line_right, dot_corner, lbl_corner,
            steps_card, check_card,
        )
        self.remove(check_card)

        self.play(Write(header), FadeIn(top_eq), Create(line_base), Create(curve_left), Create(line_right), FadeIn(steps_card), run_time=2.0)
        self.play(FadeIn(dot_corner), FadeIn(lbl_corner), run_time=1.0)
        self.wait(1.6)

        # 演示不拆分导致越界
        self.add_fixed_in_frame_mobjects(curve_ext, over_fill, warn_pill)
        self.play(Create(curve_ext), FadeIn(over_fill), FadeIn(warn_pill), run_time=1.8)
        self.wait(2.2)

        # 消除越界，切分 D1 / D2
        self.play(FadeOut(over_fill), FadeOut(curve_ext), FadeOut(warn_pill), run_time=1.0)
        self.add_fixed_in_frame_mobjects(split_line, d1_fill, d2_fill, lbl_d1, lbl_d2, check_card)
        self.play(Create(split_line), FadeIn(d1_fill), FadeIn(d2_fill), FadeIn(lbl_d1), FadeIn(lbl_d2), FadeIn(check_card), run_time=2.0)
        self.wait(4.5)


class S5Summary(ThreeDScene):
    """分镜 5：考场速记 — 三步换序穿线不漏块"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=62 * DEGREES, theta=-45 * DEGREES, zoom=0.76)

        solid, _, _ = make_triangle_roof(opacity=0.16, color=COLOR_BLUE)
        solid.move_to(np.array([-1.2, -1.0, -0.7]), aligned_edge=np.array([-1, -1, -1]))
        self.add(solid)

        card = RoundedRectangle(
            corner_radius=0.22,
            width=11.6,
            height=4.05,
            fill_color=COLOR_WHITE,
            fill_opacity=0.96,
            stroke_color=COLOR_AMBER,
            stroke_width=3.0,
        ).shift(UP * 0.65)

        title = Text("考场速记：三步换序穿线不漏块", font=CN_FONT, font_size=31, color="#B45309", weight=BOLD)
        title.move_to(card.get_top() + DOWN * 0.62)

        main_eq = MathTex(
            r"\iint_D f(x,y)\,d\sigma = ",
            r"\int_a^b dx \int_{\varphi_1(x)}^{\varphi_2(x)} f\,dy",
            r" = ",
            r"\int_c^d dy \int_{\psi_1(y)}^{\psi_2(y)} f\,dx",
            font_size=28,
            color=TEXT_DARK,
        ).move_to(card.get_center() + UP * 0.12)
        main_eq[1].set_color(COLOR_BLUE)
        main_eq[3].set_color(COLOR_GREEN)

        slogan = Text("口诀：写不等式 → 画图标交点 → 换向穿线", font=CN_FONT, font_size=24, color="#047857", weight=BOLD)
        slogan.move_to(card.get_bottom() + UP * 0.98)

        note = Text("入口或出口换曲线才分块  ·  外层限为常数", font=CN_FONT, font_size=19, color=TEXT_MUTED)
        note.move_to(card.get_bottom() + UP * 0.45)

        next_ep = make_pill(
            Text("下节预告：极坐标面积微元为什么多出 r ？", font=CN_FONT, font_size=20, color="#B45309"),
            border=COLOR_AMBER, bg="#FFFBEB",
        ).next_to(card, DOWN, buff=0.22)

        group = VGroup(card, title, main_eq, slogan, note, next_ep)
        self.add_fixed_in_frame_mobjects(group)

        self.begin_ambient_camera_rotation(rate=0.07)
        self.play(FadeIn(card), Write(title), Write(main_eq), run_time=2.0)
        self.play(FadeIn(slogan), FadeIn(note), FadeIn(next_ep), run_time=1.5)
        self.wait(4.5)
        self.stop_ambient_camera_rotation()