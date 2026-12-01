import sympy as sp
from sympy.calculus.util import continuous_domain
from sympy.calculus.util import periodicity

class MathEngine:

    @staticmethod
    def solve_equation(expression):

        x = sp.symbols("x")

        equation = sp.sympify(expression)

        solutions = sp.solve(
            equation,
            x
        )


        real_solutions = []

        for solution in solutions:

            if solution.is_real:
                real_solutions.append(
                    float(solution)
                )

        return MathEngine.normalize_roots(
            real_solutions
        )

    # Solves periodic functions and returns their periodicity so all possible solutions can be generated
    # The roots returned are the ones from 0 up to (not including) one period, which is what students are asked to enter.
    @staticmethod
    def solve_periodic_equation(expression):
        #Prepare equation and symbols - right now this is inefficient since it is also done under "#Get roots"
        x = sp.symbols("x")
        equation = sp.sympify(expression)

        #Get roots
        roots = MathEngine.solve_equation(expression)

        # Calculate period
        period = periodicity(equation, x)
        if period is None or period == 0:
            return roots, period

        period = MathEngine.shortest_period(equation, x, period)

        # sp.solve can give roots outside the first period (tan(x) = -1 gives -pi/4), so move each one into [0, period)
        return MathEngine.roots_in_first_period(roots, float(period)), period

    @staticmethod
    def shortest_period(equation, x, period):
        """SymPy's periodicity gives a period, but not always the shortest one: for sin(x)**2 and cos(x)**2 it says 2*pi, though they repeat every pi.
        So check whether a whole fraction of it (period/2, period/3, ...) is also a period, and keep shortening while one is."""
        shortened = True
        while shortened:
            shortened = False
            for parts in range(2, 7):
                candidate = period / parts
                if MathEngine._is_period(equation, x, candidate):
                    period = candidate
                    shortened = True
                    break
        return period

    @staticmethod
    def _is_period(equation, x, candidate):
        """True if equation(x + candidate) == equation(x) for every x."""
        difference = equation.subs(x, x + candidate) - equation

        # Quick numeric check first: most candidates fail at one of these points, which saves a slow simplify
        for point in (0.37, 1.13, 2.71, -0.59):
            try:
                value = complex(difference.subs(x, point).evalf())
            except (TypeError, ValueError):
                return False
            if abs(value) > 1e-9:
                return False

        try:
            return sp.simplify(difference) == 0
        except Exception:
            return False

    @staticmethod
    def roots_in_first_period(roots, period):
        """Each root moved into [0, period) by adding or subtracting whole periods, without duplicates, sorted."""
        moved = []
        for root in roots:
            root = root % period
            # Floating point can leave a root a hair below the period, which is really 0
            if abs(root - period) < 1e-5:
                root = 0.0
            root = round(root, 6)
            # Two roots one period apart land on the same spot, give or take rounding (1.047197 and 1.047198)
            if not any(abs(root - other) < 1e-5 for other in moved):
                moved.append(root)
        return sorted(moved)

    @staticmethod
    def convert_expression(expression):
        return sp.sympify(expression)

    @staticmethod
    def expression_match(expression1, expression2):
        equation1 = MathEngine.convert_expression(expression1)
        equation2 = MathEngine.convert_expression(expression2)
        if sp.simplify(equation1 - equation2) == 0:
            return True
        return False

    @staticmethod
    def normalize_roots(roots):

        normalized = []

        for root in roots:

            rounded = round(
                float(root),
                6
            )

            if rounded not in normalized:

                normalized.append(
                    rounded
                )

        return normalized

    @staticmethod
    def get_domain(expression):

        x = sp.symbols("x")

        expr = sp.sympify(expression)

        return continuous_domain(
            expr,
            x,
            sp.S.Reals
        )

    @staticmethod
    def get_sampling_intervals(expression):

        x = sp.symbols("x")

        expr = sp.sympify(expression)

        domain = MathEngine.get_domain(
            expression
        )

        roots = MathEngine.solve_equation(
            expression
        )

        # Default viewing window
        view_min = -5
        view_max = 5

        # Always include the roots with some padding
        if roots:

            view_min = min(
                view_min,
                min(roots) - 2
            )

            view_max = max(
                view_max,
                max(roots) + 2
            )

        intervals = []

        # ===========================
        # Entire real line
        # ===========================

        if domain == sp.S.Reals:

            return [
                (view_min, view_max)
            ]

        # ===========================
        # Single interval
        # ===========================

        if isinstance(domain, sp.Interval):

            if domain.start.is_finite:
                left = float(domain.start)
            else:
                left = view_min

            if domain.end.is_finite:
                right = float(domain.end)
            else:
                right = view_max

            if domain.left_open:
                left += 0.01

            if domain.right_open:
                right -= 0.01

            # Expand to include roots
            left = min(left, view_min)
            right = max(right, view_max)

            return [
                (left, right)
            ]

        # ===========================
        # Union of intervals
        # ===========================

        if isinstance(domain, sp.Union):

            for part in domain.args:

                if not isinstance(
                    part,
                    sp.Interval
                ):
                    continue

                if part.start.is_finite:
                    left = float(part.start)
                else:
                    left = view_min

                if part.end.is_finite:
                    right = float(part.end)
                else:
                    right = view_max

                if part.left_open:
                    left += 0.01

                if part.right_open:
                    right -= 0.01

                intervals.append(
                    (
                        left,
                        right
                    )
                )

            return intervals

        # Fallback
        return [
            (view_min, view_max)
        ]
    

if __name__ == "__main__":

    tests = [
        "x**2 - 4",
        "2*x + 4",
        "sqrt(x) - 3",
        "log(x) - 2",
        "1/x",
        "1/(x-2)",
        "exp(x)-5"
    ]

    for expr in tests:

        print(expr)
        print(MathEngine.get_domain(expr))
        print()

    print(MathEngine.get_sampling_intervals("1/(x-2)"))
    