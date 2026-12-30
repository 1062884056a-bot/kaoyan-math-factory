from __future__ import annotations

import mpmath
import sympy as sp


def verify_non_elementary_signals() -> None:
    x, y = sp.symbols("x y", real=True)

    f_exp = sp.integrate(sp.exp(y**2), y)
    assert f_exp.has(sp.erfi, sp.erf, sp.Integral), (
        f"Expected non-elementary antiderivative for exp(y^2), got: {f_exp}"
    )

    f_sinc_x = sp.integrate(sp.sin(x) / x, x)
    f_sinc_y = sp.integrate(sp.sin(y) / y, y)
    assert f_sinc_x.has(sp.Si, sp.Integral), (
        f"Expected Si for sin(x)/x, got: {f_sinc_x}"
    )
    assert f_sinc_y.has(sp.Si, sp.Integral), (
        f"Expected Si for sin(y)/y, got: {f_sinc_y}"
    )
    print("[OK] Signal integrands confirmed non-elementary (exp(y^2), sin(x)/x, sin(y)/y).")


def verify_example_1_single_block() -> None:
    """S1-S3: int_0^1 dx int_x^1 exp(y^2) dy == int_0^1 dy int_0^y exp(y^2) dx == (e - 1)/2."""
    x, y, u = sp.symbols("x y u", real=True)

    # Boundary intersections for triangle bounded by x=0, y=1, y=x
    v1 = sp.solve([x, y - x], (x, y), dict=True)[0]
    v2 = sp.solve([x, y - 1], (x, y), dict=True)[0]
    v3 = sp.solve([y - x, y - 1], (x, y), dict=True)[0]
    assert (v1[x], v1[y]) == (0, 0)
    assert (v2[x], v2[y]) == (0, 1)
    assert (v3[x], v3[y]) == (1, 1)

    # Exact rational grid equivalence: X-type (0<=x<=1, x<=y<=1) vs Y-type (0<=y<=1, 0<=x<=y)
    for i in range(0, 11):
        xi = sp.Rational(i, 10)
        for j in range(0, 11):
            yi = sp.Rational(j, 10)
            in_x_type = (0 <= xi <= 1) and (xi <= yi <= 1)
            in_y_type = (0 <= yi <= 1) and (0 <= xi <= yi)
            assert in_x_type == in_y_type, f"Mismatch at ({xi}, {yi})"

    # Spot check interior vs exterior
    assert (0 <= sp.Rational(1, 4) <= 1) and (sp.Rational(1, 4) <= sp.Rational(3, 4) <= 1)
    assert not ((0 <= sp.Rational(3, 4) <= 1) and (sp.Rational(3, 4) <= sp.Rational(1, 4) <= 1))

    # Area check
    area_x = sp.integrate(1, (y, x, 1), (x, 0, 1))
    area_y = sp.integrate(1, (x, 0, y), (y, 0, 1))
    assert area_x == sp.Rational(1, 2)
    assert area_y == sp.Rational(1, 2)

    # Symbolic swapped integral & u-substitution step (u = y^2)
    inner_x = sp.integrate(sp.exp(y**2), (x, 0, y))
    assert sp.simplify(inner_x - y * sp.exp(y**2)) == 0

    i1_swap = sp.integrate(inner_x, (y, 0, 1))
    i1_sub = sp.Rational(1, 2) * sp.integrate(sp.exp(u), (u, 0, 1))
    i1_expected = (sp.E - 1) / 2
    assert sp.simplify(i1_swap - i1_expected) == 0
    assert sp.simplify(i1_sub - i1_expected) == 0

    # Independent high-precision numerical check for original dx dy order
    mpmath.mp.dps = 15
    tol = mpmath.mpf("1e-10")
    i1_orig_num = mpmath.quad(
        lambda xx: mpmath.quad(lambda yy: mpmath.exp(yy**2), [xx, 1]),
        [0, 1],
    )
    i1_swap_num = mpmath.quad(
        lambda yy: mpmath.quad(lambda xx: mpmath.exp(yy**2), [0, yy]),
        [0, 1],
    )
    i1_exp_num = (mpmath.e - 1) / 2
    assert abs(i1_orig_num - i1_exp_num) < tol
    assert abs(i1_swap_num - i1_exp_num) < tol
    assert abs(i1_orig_num - i1_swap_num) < tol
    print(f"[OK] Example 1 verified: (e - 1)/2 = {mpmath.nstr(i1_exp_num, 12)}")


def verify_example_2_split_block() -> None:
    """S4: int_0^1 dy int_{y^2}^{2-y} f(x,y) dx == D1 (x in [0,1]) + D2 (x in [1,2])."""
    x, y = sp.symbols("x y", real=True)

    # Solve intersection of x = y^2 and x = 2 - y (with y >= 0)
    sols = sp.solve([x - y**2, x - (2 - y)], (x, y), dict=True)
    pos_sols = [s for s in sols if s[y] >= 0]
    assert len(pos_sols) == 1, f"Expected unique turning point, got: {pos_sols}"
    assert pos_sols[0][x] == 1 and pos_sols[0][y] == 1

    # Bottom intercepts at y = 0
    assert sp.Integer(0) ** 2 == 0
    assert 2 - sp.Integer(0) == 2

    # Exact rational grid equivalence: Y-type vs split X-type (D1 U D2)
    for i in range(0, 17):
        xi = sp.Rational(i, 8)  # 0 to 2
        for j in range(0, 9):
            yi = sp.Rational(j, 8)  # 0 to 1
            in_orig_y = (0 <= yi <= 1) and (yi**2 <= xi <= 2 - yi)
            # For xi >= 0, yi >= 0: yi <= sqrt(xi) <=> yi**2 <= xi
            in_d1 = (0 <= xi <= 1) and (yi >= 0) and (yi**2 <= xi)
            in_d2 = (1 < xi <= 2) and (0 <= yi <= 2 - xi)
            assert in_orig_y == (in_d1 or in_d2), f"Mismatch at ({xi}, {yi})"

    # Spot check overshoot point (3/2, 1): inside buggy unsplit [0, sqrt(x)], outside true D
    ox, oy = sp.Rational(3, 2), sp.Integer(1)
    assert oy**2 <= ox  # inside buggy unsplit region y <= sqrt(x)
    assert not ((0 <= oy <= 1) and (oy**2 <= ox <= 2 - oy))  # outside true D

    # Area verification matching S4 narration (2/3 + 1/2 = 7/6)
    area_orig = sp.integrate(1, (x, y**2, 2 - y), (y, 0, 1))
    area_d1 = sp.integrate(1, (y, 0, sp.sqrt(x)), (x, 0, 1))
    area_d2 = sp.integrate(1, (y, 0, 2 - x), (x, 1, 2))
    assert area_d1 == sp.Rational(2, 3)
    assert area_d2 == sp.Rational(1, 2)
    assert area_orig == sp.Rational(7, 6)
    assert sp.simplify(area_orig - (area_d1 + area_d2)) == 0

    # Buggy unsplit integral overshoot verification
    area_wrong_unsplit = sp.integrate(1, (y, 0, sp.sqrt(x)), (x, 0, 2))
    area_overshoot = sp.integrate(sp.sqrt(x) - (2 - x), (x, 1, 2))
    assert sp.simplify(area_wrong_unsplit - 4 * sp.sqrt(2) / 3) == 0
    assert sp.simplify(area_wrong_unsplit - area_orig - area_overshoot) == 0
    assert area_overshoot.evalf() > 0

    # Symbolic swap equality on multiple non-symmetric integrands
    test_funcs = [
        ("x + 2y", x + 2 * y, sp.Rational(19, 10)),
        ("x^2*y - 3xy^2 + y^3", x**2 * y - 3 * x * y**2 + y**3, None),
        ("exp(y)*(x + 1)", sp.exp(y) * (x + 1), 6 - sp.E),
    ]
    for name, f_expr, expected in test_funcs:
        val_orig = sp.integrate(f_expr, (x, y**2, 2 - y), (y, 0, 1))
        val_d1 = sp.integrate(f_expr, (y, 0, sp.sqrt(x)), (x, 0, 1))
        val_d2 = sp.integrate(f_expr, (y, 0, 2 - x), (x, 1, 2))
        val_swap = val_d1 + val_d2
        assert sp.simplify(val_orig - val_swap) == 0, (
            f"Swap mismatch for {name}: orig={val_orig}, swap={val_swap}"
        )
        if expected is not None:
            assert sp.simplify(val_orig - expected) == 0, (
                f"Expected mismatch for {name}: got={val_orig}, expected={expected}"
            )
        print(f"[OK] Symbolic swap matched for f(x,y) = {name}: {sp.simplify(val_orig)}")

    # Independent numerical swap check on transcendental integrand sin(x*y) + exp(-x^2)
    mpmath.mp.dps = 15
    tol = mpmath.mpf("1e-9")

    def g(xx: mpmath.mpf, yy: mpmath.mpf) -> mpmath.mpf:
        return mpmath.sin(xx * yy) + mpmath.exp(-(xx**2))

    num_orig = mpmath.quad(
        lambda yy: mpmath.quad(lambda xx: g(xx, yy), [yy**2, 2 - yy]),
        [0, 1],
    )
    num_d1 = mpmath.quad(
        lambda xx: mpmath.quad(lambda yy: g(xx, yy), [0, mpmath.sqrt(xx)]),
        [0, 1],
    )
    num_d2 = mpmath.quad(
        lambda xx: mpmath.quad(lambda yy: g(xx, yy), [0, 2 - xx]),
        [1, 2],
    )
    assert abs(num_orig - (num_d1 + num_d2)) < tol
    print(
        "[OK] Example 2 verified: area = 2/3 + 1/2 = 7/6, "
        f"overshoot = {float(area_overshoot.evalf()):.6f}, "
        f"num_swap = {mpmath.nstr(num_d1 + num_d2, 10)}"
    )


def main() -> None:
    verify_non_elementary_signals()
    verify_example_1_single_block()
    verify_example_2_split_block()
    print("ALL VERIFICATION ASSERTIONS SUCCEEDED.")


if __name__ == "__main__":
    main()