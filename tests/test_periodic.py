"""
Periods and period answers. Run from the project root with:

    python -m pytest tests
"""

import contextlib
import io

import pytest
import sympy as sp

from math_helper.math_engine import MathEngine
from math_helper.math_problem_parser import MathProblemParser


@pytest.mark.parametrize("expression, period, roots", [
    ("sin(x)", 2 * sp.pi, [0.0, 3.141593]),
    ("tan(x) + 1", sp.pi, [2.356194]),            # sp.solve says -pi/4
    ("sin(x)**2", sp.pi, [0.0]),                  # SymPy's periodicity says 2*pi
    ("cos(x)**2 - 1/4", sp.pi, [1.047198, 2.094395]),
    ("sin(3*x) - 1/2", 2 * sp.pi / 3, [0.174533, 0.872665]),
])
def test_solve_periodic_equation(expression, period, roots):
    found_roots, found_period = MathEngine.solve_periodic_equation(expression)
    assert sp.simplify(found_period - period) == 0
    assert found_roots == pytest.approx(roots, abs=1e-5)


def check(expression, roots, period=None, periodic=True):
    # The parser prints debugging output; keep the test output readable
    with contextlib.redirect_stdout(io.StringIO()):
        if periodic:
            return MathProblemParser.parse_periodic_equation(expression, roots, period)
        return MathProblemParser.parse(expression, roots, period)


PI = 3.141592653589793


@pytest.mark.parametrize("roots, period, verdict, status", [
    ([0, PI], "2*pi", "correct_period", "correct"),
    ([0, PI], "6.2832", "correct_period", "correct"),   # within the tolerance
    ([0, PI], "pi", "wrong_period", "wrong"),
    ([0, PI], None, "missing_period", "missing"),
    # The period is judged even when the roots aren't right
    ([0], "2*pi", "missed_root", "correct"),
    ([0], "pi", "missed_root", "wrong"),
    ([1], None, "wrong_root", "missing"),
])
def test_periodic_answers(roots, period, verdict, status):
    plan = check("sin(x)", roots, period)
    assert plan.explanation_type == verdict
    assert plan.additional_info["period_status"] == status


@pytest.mark.parametrize("roots, period, verdict, status", [
    ([-2, 2], None, "correct", "not_needed"),
    ([-2, 2], "2*pi", "correct", "not_periodic"),
    ([2], "pi", "missed_root", "not_periodic"),
])
def test_non_periodic_answers(roots, period, verdict, status):
    plan = check("x**2 - 4", roots, period, periodic=False)
    assert plan.explanation_type == verdict
    assert plan.additional_info["period_status"] == status
