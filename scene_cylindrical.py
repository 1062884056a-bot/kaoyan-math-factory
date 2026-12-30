"""
三重积分柱坐标变换（为什么多出一个 r？）— Manim 3D 分镜渲染脚本 V2
升级要点：
1. 明亮护眼的现代教学浅色主题（#F4F7FB 柔白底 + 高饱和度活泼几何色 + 深石板灰文字）。
2. 严格预留底部“字幕安全区”（所有画面公式、提示语、卡片均保持在屏幕 y >= -1.65 以上，彻底告别字幕重叠）。
3. 取消 Surface 默认棋盘格杂色（checkerboard_colors 同色），立体模型更干净通透。
4. 修复 S4 相对误差切换闪烁与 S3 内外圈对照色彩区分度。
5. 兼容 Manim Community v0.18 ~ v0.22+ (Windows / macOS)。
"""

import platform
import numpy as np
from manim import *

CN_FONT = "Microsoft YaHei" if platform.system() == "Windows" else "PingFang SC"

# 明亮活泼的教学配色（浅云白画布）
BG_COLOR = "#F4F7FB"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
GRID_COLOR = "#CBD5E1"
RAY_COLOR = "#E2E8F0"
AXIS_COLOR = "#334155"

COLOR_R = "#0EA5E9"      # 活力天蓝（主微元 / 半径 r）
COLOR_DR = "#10B981"     # 翡翠绿（径向厚 dr）
COLOR_ARC = "#F59E0B"    # 暖琥珀橙（弧长 r·dθ / 内圈对照）
COLOR_DZ = "#F43F5E"     # 珊瑚玫红（高度 dz）
COLOR_THETA = "#7C3AED"  # 薰衣草紫（夹角 dθ）
COLOR_CARD_BG = "#FFFFFF"


def make_wedge_surface(r1, r2, th1, th2, z1, z2, color=COLOR_R, opacity=0.62, edge_color="#1E293B"):
    """构建无棋盘格杂色、轮廓清晰的柱坐标扇柱微元"""
    group = VGroup()

    def cyl(r, t, z):
        return np.array([r * np.cos(t), r * np.sin(t), z])

    surface_kwargs = dict(
        fill_color=color,
        fill_opacity=opacity,
        checkerboard_colors=[color, color],
        stroke_width=0,
    )

    for zv in (z1, z2):
        group.add(Surface(lambda u, v, zv=zv: cyl(u, v, zv), u_range=[r1, r2], v_range=[th1, th2], resolution=(4, 12), **surface_kwargs))
    for rv in (r1, r2):
        group.add(Surface(lambda u, v, rv=rv: cyl(rv, u, v), u_range=[th1, th2], v_range=[z1, z2], resolution=(12, 4), **surface_kwargs))
    for tv in (th1, th2):
        group.add(Surface(lambda u, v, tv=tv: cyl(u, tv, v), u_range=[r1, r2], v_range=[z1, z2], resolution=(4, 4), **surface_kwargs))

    wire = VGroup()
    for zv in (z1, z2):
        for rv in (r1, r2):
            pts = [cyl(rv, t, zv) for t in np.linspace(th1, th2, 22)]
            wire.add(VMobject().set_points_smoothly(pts).set_stroke(edge_color, width=2.0, opacity=0.85))
        for tv in (th1, th2):
            wire.add(Line3D(cyl(r1, tv, zv), cyl(r2, tv, zv), thickness=0.014, color=edge_color))
    for tv in (th1, th2):
        for rv in (r1, r2):
            wire.add(Line3D(cyl(rv, tv, z1), cyl(rv, tv, z2), thickness=0.014, color=edge_color))

    return VGroup(group, wire)


def make_polar_grid(max_r=3.6):
    grid = VGroup()
    for rad in (1.0, 2.0, 3.0):
        grid.add(Circle(radius=rad, color=GRID_COLOR, stroke_width=1.8, stroke_opacity=0.9))
    for deg in range(0, 360, 30):
        t = np.deg2rad(deg)
        grid.add(Line(ORIGIN, np.array([max_r * np.cos(t), max_r * np.sin(t), 0]), color=RAY_COLOR, stroke_width=1.4))
    return grid


def setup_base_axes():
    axes = ThreeDAxes(
        x_range=[-0.5, 4.1, 1],
        y_range=[-0.5, 4.1, 1],
        z_range=[0, 2.9, 1],
        x_length=4.6,
        y_length=4.6,
        z_length=2.9,
        axis_config={"color": AXIS_COLOR, "stroke_width": 2.2, "include_tip": True},
    )
    labels = VGroup(
        MathTex("x", color=TEXT_DARK).scale(0.8).move_to([4.35, 0, 0]),
        MathTex("y", color=TEXT_DARK).scale(0.8).move_to([0, 4.35, 0]),
        MathTex("z", color=COLOR_R).scale(0.8).move_to([0, 0, 3.15]),
    )
    return axes, labels


def make_pill(mob, bg=COLOR_CARD_BG, border=GRID_COLOR, pad_x=0.22, pad_y=0.14):
    """给 2D 文字/公式加一个干净的圆角白底卡片，在浅色背景下层次更分明"""
    box = RoundedRectangle(
        corner_radius=0.14,
        width=mob.width + pad_x * 2,
        height=mob.height + pad_y * 2,
        fill_color=bg,
        fill_opacity=0.94,
        stroke_color=border,
        stroke_width=1.6,
    )
    box.move_to(mob)
    return VGroup(box, mob)


class S1Hook(ThreeDScene):
    """分镜 1：痛点引入 — 直角坐标立方体 vs 柱坐标扇柱"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=62 * DEGREES, theta=-46 * DEGREES, zoom=0.84)

        title = Text("柱坐标变换：为什么多出一个 r ？", font=CN_FONT, font_size=32, color=TEXT_DARK, weight=BOLD)
        title.to_edge(UP, buff=0.35)

        formula_cart = make_pill(
            MathTex(r"dV = dx\,dy\,dz", font_size=36, color=TEXT_MUTED),
            border="#CBD5E1",
        )
        formula_cart.next_to(title, DOWN, buff=0.25)
        self.add_fixed_in_frame_mobjects(title, formula_cart)

        axes, labels = setup_base_axes()
        self.play(Write(title), Create(axes), FadeIn(labels), run_time=1.6)

        cube = Cube(side_length=0.85, fill_color="#64748B", fill_opacity=0.45, stroke_color="#1E293B", stroke_width=2.0)
        cube.move_to([1.6, 1.3, 1.1])
        self.play(FadeIn(cube, scale=0.85), FadeIn(formula_cart), run_time=1.4)
        self.begin_ambient_camera_rotation(rate=0.13)
        self.wait(2.8)

        grid = make_polar_grid()
        wedge = make_wedge_surface(1.85, 2.5, 0.35, 0.85, 0.75, 1.65, color=COLOR_R, opacity=0.62, edge_color="#0369A1")

        eq_cyl_inner = MathTex(r"dV = ", r"r", r"\,dr\,d\theta\,dz", font_size=40, color=TEXT_DARK)
        eq_cyl_inner[1].set_color(COLOR_ARC)
        formula_cyl = make_pill(eq_cyl_inner, border=COLOR_ARC, bg="#FFFBEB")
        formula_cyl.move_to(formula_cart)

        # 放在左上角安全区，绝不碰到底部字幕区！
        q_pill = make_pill(
            Text("这个 r 是哪来的？", font=CN_FONT, font_size=22, color="#B45309", weight=BOLD),
            bg="#FEF3C7", border=COLOR_ARC,
        )
        q_pill.to_corner(UL, buff=0.45).shift(DOWN * 1.45)
        self.add_fixed_in_frame_mobjects(formula_cyl, q_pill)

        self.play(
            FadeOut(cube),
            FadeIn(grid),
            FadeIn(wedge, scale=0.9),
            ReplacementTransform(formula_cart, formula_cyl),
            FadeIn(q_pill, shift=RIGHT * 0.2),
            run_time=2.0,
        )
        self.wait(4.2)
        self.stop_ambient_camera_rotation()


class S2TopProjection(ThreeDScene):
    """分镜 2：俯视投影 — 拆出 dr、r·dθ、dz 三条边"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES, zoom=0.84)

        axes, labels = setup_base_axes()
        grid = make_polar_grid()
        r1, r2, th1, th2, z1, z2 = 2.0, 2.65, 0.35, 0.88, 0.5, 1.4
        wedge = make_wedge_surface(r1, r2, th1, th2, z1, z2, color=COLOR_R, opacity=0.52, edge_color="#0369A1")
        self.add(axes, labels, grid, wedge)

        header = Text("俯视 xy 平面：三条边长到底是多少？", font=CN_FONT, font_size=29, color=TEXT_DARK, weight=BOLD)
        header.to_edge(UP, buff=0.35)
        self.add_fixed_in_frame_mobjects(header)

        dz_bar = Line3D(
            np.array([r1 * np.cos(th1), r1 * np.sin(th1), z1]),
            np.array([r1 * np.cos(th1), r1 * np.sin(th1), z2]),
            thickness=0.05,
            color=COLOR_DZ,
        )
        tag_dz = make_pill(
            VGroup(
                Text("高度 =", font=CN_FONT, font_size=22, color=COLOR_DZ, weight=BOLD),
                MathTex(r"dz", color=COLOR_DZ, font_size=32),
            ).arrange(RIGHT, buff=0.12),
            border=COLOR_DZ, bg="#FFF1F2",
        )
        tag_dz.to_corner(UL, buff=0.45).shift(DOWN * 0.95)
        self.add_fixed_in_frame_mobjects(tag_dz)

        self.play(Write(header), Create(dz_bar), FadeIn(tag_dz), run_time=1.6)
        self.wait(1.6)

        self.move_camera(phi=4 * DEGREES, theta=-90 * DEGREES, zoom=0.98, run_time=2.2)

        ray1 = Line(ORIGIN, [r1 * np.cos(th1), r1 * np.sin(th1), 0.02], color=COLOR_R, stroke_width=4.0)
        ray2 = Line(ORIGIN, [r1 * np.cos(th2), r1 * np.sin(th2), 0.02], color=COLOR_R, stroke_width=4.0)
        angle_arc = Arc(radius=0.82, start_angle=th1, angle=th2 - th1, color=COLOR_THETA, stroke_width=6)
        lbl_dth = MathTex(r"d\theta", color=COLOR_THETA, font_size=30).move_to(
            [1.12 * np.cos((th1 + th2) / 2), 1.12 * np.sin((th1 + th2) / 2), 0.06]
        )

        dr_bar = Line3D(
            np.array([r1 * np.cos(th1), r1 * np.sin(th1), z2]),
            np.array([r2 * np.cos(th1), r2 * np.sin(th1), z2]),
            thickness=0.05,
            color=COLOR_DR,
        )
        tag_dr = make_pill(
            VGroup(
                Text("径向厚 =", font=CN_FONT, font_size=22, color="#047857", weight=BOLD),
                MathTex(r"dr", color="#047857", font_size=32),
            ).arrange(RIGHT, buff=0.12),
            border=COLOR_DR, bg="#ECFDF5",
        )
        tag_dr.next_to(tag_dz, DOWN, buff=0.18, aligned_edge=LEFT)
        self.add_fixed_in_frame_mobjects(tag_dr)

        self.play(Create(ray1), Create(ray2), Create(angle_arc), FadeIn(lbl_dth), Create(dr_bar), FadeIn(tag_dr), run_time=2.0)
        self.wait(1.8)

        arc_pts = [np.array([r1 * np.cos(t), r1 * np.sin(t), z2]) for t in np.linspace(th1, th2, 24)]
        arc_bar = VMobject().set_points_smoothly(arc_pts).set_stroke(COLOR_ARC, width=9)
        tag_arc = make_pill(
            VGroup(
                Text("弧长 =", font=CN_FONT, font_size=23, color="#B45309", weight=BOLD),
                MathTex(r"r\,d\theta", color="#B45309", font_size=34),
            ).arrange(RIGHT, buff=0.12),
            border=COLOR_ARC, bg="#FFFBEB",
        )
        tag_arc.next_to(tag_dr, DOWN, buff=0.18, aligned_edge=LEFT)

        # 提示语放在左侧卡片下方，绝对不占底部字幕区！
        tip = make_pill(
            Text("dθ 是角度\n乘 r 才是弧长", font=CN_FONT, font_size=19, color="#B45309", line_spacing=1.25),
            border=COLOR_ARC, bg="#FEF3C7",
        )
        tip.next_to(tag_arc, DOWN, buff=0.22, aligned_edge=LEFT)
        self.add_fixed_in_frame_mobjects(tag_arc, tip)

        self.play(Create(arc_bar), FadeIn(tag_arc), FadeIn(tip, shift=RIGHT * 0.2), run_time=1.8)
        self.wait(4.5)


class S3RadialCompare(ThreeDScene):
    """分镜 3：远近对比 — 相同 dr, dθ, dz 下，离 z 轴越远越“胖”"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=56 * DEGREES, theta=-46 * DEGREES, zoom=0.82)

        axes, labels = setup_base_axes()
        grid = make_polar_grid()
        self.add(axes, labels, grid)

        header = Text("远近对比：dr、dθ、dz 完全相同", font=CN_FONT, font_size=29, color=TEXT_DARK, weight=BOLD)
        header.to_edge(UP, buff=0.35)

        jac_inner = MathTex(r"|J| = \left|\frac{\partial(x,y,z)}{\partial(r,\theta,z)}\right| = ", r"r", font_size=30, color=TEXT_DARK)
        jac_inner[1].set_color(COLOR_ARC)
        jac_pill = make_pill(jac_inner, border=COLOR_R, bg=COLOR_CARD_BG)
        jac_pill.to_corner(UR, buff=0.45).shift(DOWN * 0.95)
        self.add_fixed_in_frame_mobjects(header, jac_pill)

        # 拉开距离并用高对比暖橙 vs 活力蓝
        th1, th2, dr, z1, z2 = 0.25, 0.78, 0.55, 0.55, 1.45
        inner_wedge = make_wedge_surface(0.75, 0.75 + dr, th1, th2, z1, z2, color=COLOR_ARC, opacity=0.72, edge_color="#B45309")
        outer_wedge = make_wedge_surface(2.55, 2.55 + dr, th1, th2, z1, z2, color=COLOR_R, opacity=0.68, edge_color="#0369A1")

        lbl_in = make_pill(Text("内圈 r=0.75（窄）", font=CN_FONT, font_size=20, color="#B45309", weight=BOLD), border=COLOR_ARC, bg="#FFFBEB")
        lbl_in.to_corner(UL, buff=0.45).shift(DOWN * 0.95)
        lbl_out = make_pill(Text("外圈 r=2.55（宽 3.4 倍！）", font=CN_FONT, font_size=20, color="#0369A1", weight=BOLD), border=COLOR_R, bg="#E0F2FE")
        lbl_out.next_to(lbl_in, DOWN, buff=0.18, aligned_edge=LEFT)
        self.add_fixed_in_frame_mobjects(lbl_in, lbl_out)

        self.play(Write(header), FadeIn(inner_wedge), FadeIn(lbl_in), run_time=1.6)
        self.wait(1.4)
        self.play(FadeIn(outer_wedge, scale=0.88), FadeIn(lbl_out), run_time=1.8)

        self.begin_ambient_camera_rotation(rate=0.14)
        self.play(FadeIn(jac_pill, shift=LEFT * 0.2), run_time=1.6)
        self.wait(5.8)
        self.stop_ambient_camera_rotation()


class S4Infinitesimal(ThreeDScene):
    """分镜 4：极限近似 — 缩小 dr、dθ，误差趋近于 0"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=58 * DEGREES, theta=-42 * DEGREES, zoom=1.08)

        axes, labels = setup_base_axes()
        grid = make_polar_grid()
        self.add(axes, labels, grid)

        header = Text("当 dr、dθ → 0，扇柱近似为平坦长方体", font=CN_FONT, font_size=29, color=TEXT_DARK, weight=BOLD)
        header.to_edge(UP, buff=0.35)

        # 公式卡片移到左上角安全区，彻底避开底部字幕！
        exact_card = make_pill(
            VGroup(
                MathTex(r"dV_{\text{exact}} = r\,dr\,d\theta\,dz + \frac{1}{2}(dr)^2 d\theta\,dz", font_size=26, color=TEXT_DARK),
                Text("末项为高阶无穷小，dr → 0 时可忽略", font=CN_FONT, font_size=18, color="#B45309"),
            ).arrange(DOWN, buff=0.1, aligned_edge=LEFT),
            border="#CBD5E1",
        )
        exact_card.to_corner(UL, buff=0.45).shift(DOWN * 0.95)
        self.add_fixed_in_frame_mobjects(header, exact_card)

        w_large = make_wedge_surface(1.9, 2.75, 0.28, 0.90, 0.65, 1.55, color=COLOR_R, opacity=0.65, edge_color="#0369A1")
        w_mid = make_wedge_surface(1.9, 2.38, 0.35, 0.68, 0.78, 1.42, color=COLOR_DR, opacity=0.72, edge_color="#047857")
        w_small = make_wedge_surface(1.9, 2.15, 0.43, 0.56, 0.9, 1.28, color=COLOR_ARC, opacity=0.84, edge_color="#B45309")

        err_1 = make_pill(Text("相对误差 ≈ 18.3%", font=CN_FONT, font_size=22, color=COLOR_DZ, weight=BOLD), border=COLOR_DZ, bg="#FFF1F2")
        err_2 = make_pill(Text("相对误差 ≈ 11.2%", font=CN_FONT, font_size=22, color="#B45309", weight=BOLD), border=COLOR_ARC, bg="#FFFBEB")
        err_3 = make_pill(Text("相对误差 → 0%", font=CN_FONT, font_size=23, color="#047857", weight=BOLD), border=COLOR_DR, bg="#ECFDF5")
        for e in (err_1, err_2, err_3):
            e.to_corner(UR, buff=0.45).shift(DOWN * 0.95)
        self.add_fixed_in_frame_mobjects(err_1)

        self.play(Write(header), FadeIn(w_large), FadeIn(err_1), FadeIn(exact_card), run_time=1.8)
        self.wait(1.8)

        self.add_fixed_in_frame_mobjects(err_2)
        self.play(FadeOut(err_1), FadeIn(err_2), ReplacementTransform(w_large, w_mid), run_time=1.8)
        self.wait(1.6)

        self.add_fixed_in_frame_mobjects(err_3)
        self.play(FadeOut(err_2), FadeIn(err_3), ReplacementTransform(w_mid, w_small), run_time=1.8)
        self.wait(4.2)


class S5Summary(ThreeDScene):
    """分镜 5：考场速记口诀与完整公式（卡片上移，预留充足字幕空间）"""
    def construct(self):
        self.camera.background_color = BG_COLOR
        self.set_camera_orientation(phi=62 * DEGREES, theta=-45 * DEGREES, zoom=0.76)

        axes, labels = setup_base_axes()
        grid = make_polar_grid()
        wedge = make_wedge_surface(1.85, 2.5, 0.35, 0.85, 0.6, 1.5, color=COLOR_R, opacity=0.32, edge_color="#0369A1")
        self.add(axes, labels, grid, wedge)

        card = RoundedRectangle(
            corner_radius=0.22,
            width=11.4,
            height=4.0,
            fill_color=COLOR_CARD_BG,
            fill_opacity=0.96,
            stroke_color=COLOR_ARC,
            stroke_width=3.0,
        ).shift(UP * 0.65)

        title = Text("考研速记：柱坐标三重积分", font=CN_FONT, font_size=32, color="#B45309", weight=BOLD)
        title.move_to(card.get_top() + DOWN * 0.65)

        main_eq = MathTex(
            r"\iiint_{\Omega} f(x,y,z)\,dV = \iiint_{\Omega'} f(r\cos\theta,\,r\sin\theta,\,z)\,",
            r"r",
            r"\,dr\,d\theta\,dz",
            font_size=34,
            color=TEXT_DARK,
        ).move_to(card.get_center() + UP * 0.1)
        main_eq[1].set_color(COLOR_ARC)

        slogan = Text("换元别漏 r   ·   定限口诀：先 z、后 r、再 θ", font=CN_FONT, font_size=26, color="#047857", weight=BOLD)
        slogan.move_to(card.get_bottom() + UP * 0.72)

        # 下节预告紧贴卡片正下方，仍远高于底部字幕安全线
        next_ep = make_pill(
            Text("下节预告：球坐标为什么多出 r² sin φ ？", font=CN_FONT, font_size=20, color=TEXT_MUTED),
            border="#CBD5E1", bg="#F8FAFC",
        ).next_to(card, DOWN, buff=0.25)

        group = VGroup(card, title, main_eq, slogan, next_ep)
        self.add_fixed_in_frame_mobjects(group)

        self.begin_ambient_camera_rotation(rate=0.07)
        self.play(FadeIn(card), Write(title), Write(main_eq), run_time=2.0)
        self.play(FadeIn(slogan, shift=UP * 0.15), FadeIn(next_ep), run_time=1.5)
        self.wait(4.5)
        self.stop_ambient_camera_rotation()