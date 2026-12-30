from manim import *

from math_helper.expression_evaluator import ExpressionEvaluator

from visualize.manim_utils import create_root_marker
from visualize.manim_utils import create_period_brace
from visualize.manim_utils import create_brace_label
from visualize.manim_utils import create_side_text

from visualize.manim_utils import (
    create_dynamic_axes,
    create_scene_title,
    format_number
)

from visualize.graph_builder import GraphBuilder

class BaseMathScene(Scene):

    PLAN = None


    def get_plan(self):

        if self.PLAN is None:
            raise ValueError(
                "Scene has no ExplanationPlan"
            )

        return self.PLAN



    def create_header(self):

        plan = self.get_plan()

        formatted_roots = ", ".join(
            format_number(root)
            for root in plan.student_roots()
        )

        title = create_scene_title(
            f"Student answer: {formatted_roots}"
        )


        equation = Text(
            f"Solve: {plan.expression}=0"
        )

        equation.scale(0.6)

        equation.next_to(
            title,
            DOWN
        )


        return title, equation



    def create_graph(self):

        plan = self.get_plan()

        #Calculculate next period if relevant
        next_period = []
        info = plan.additional_info or {}
        # Both need a root to start the period from. student_period is "" when the student gave no period
        if plan.correct_roots():
            if info.get("period") not in (None, ""):
                next_period.append(plan.correct_roots()[0] + info["period"])

            if info.get("student_period") not in (None, ""):
                next_period.append(plan.correct_roots()[0] + info["student_period"])

        #Create axes
        axes = create_dynamic_axes(
            plan.expression,
            ExpressionEvaluator,
            student_roots=plan.student_roots(),
            correct_roots=plan.correct_roots(),
            x_values=next_period
        )

        graphs = GraphBuilder.build(
            axes,
            plan.expression,
            [(axes.x_min, axes.x_max)]
        )

        return axes, graphs


    def show_student_roots(self, axes):

        plan = self.get_plan()

        dots = []
        texts = []

        t = create_side_text(axes, "Your answers:")
        t.to_edge(RIGHT)
        self.play(Write(t))

        bottom_text = t

        for root in plan.student_roots():

            marker = create_root_marker(
                axes,
                root,
                color=RED,
                label=f"x={format_number(root)}",
                elevated=False
            )

            root_label = create_side_text(axes, f"x={root}")
            root_label.next_to(bottom_text, DOWN)
            root_label.to_edge(RIGHT)
            bottom_text = root_label

            self.play(
                GrowFromCenter(marker),
                Write(root_label)
            )
            dots.append(marker[0])
            texts.append(marker[1])

        return VGroup(*dots), VGroup(*texts)


    def show_correct_roots(self, axes):

        plan = self.get_plan()

        dots = []
        texts = []

        for root in plan.correct_roots():

            marker = create_root_marker(
                axes,
                root,
                color=GREEN,
                label=f"Correct: x={format_number(root)}",
                elevated=True
            )

            self.play(
                GrowFromCenter(marker)
            )
            dots.append(marker[0])
            texts.append(marker[1])

        return VGroup(*dots), VGroup(*texts)


    def show_correct_period(self, 
        axes, 
        _brace=None, 
        _brace_text=None, 
        tex_overide=None
    ):

        plan = self.get_plan()

        # Get period
        period =  plan.additional_info["period"] 

        # Create next period point
        second_period_marker = create_root_marker(
            axes,
            plan.correct_roots()[0] + period,
            color=BLUE,
            label="Next period"
        )

        #Show first root of second period
        self.play(
            GrowFromCenter(second_period_marker)
        )

        #Create brace
        brace, brace_text = create_period_brace(
            axes,
            plan.correct_roots()[0],
            period
        )

        #Change text of brace if override is provided
        if tex_overide is not None:
            brace_text = create_brace_label(brace, tex_overide)

        #Transform old brace into new, if provided
        if _brace is not None and _brace_text is not None:
            anims = [Transform(_brace, brace),
                Transform(_brace_text, brace_text)]
            # play() takes the animations one by one, not as a list
            self.play(*anims)
        else:
            self.play(
                GrowFromCenter(brace),
                GrowFromCenter(brace_text)
            )

        #return brace
        return brace, brace_text

    def show_student_period(self, 
        axes, 
        _brace=None, 
        _brace_text=None, 
        tex_overide=None
    ):

        plan = self.get_plan()

        # Get student period
        student_period = plan.additional_info["student_period"]

        # Create point for student period
        second_period_marker = create_root_marker(
            axes,
            plan.correct_roots()[0] + student_period,
            color=RED,
            label="Student answer next period"
        )

        self.play(
            GrowFromCenter(second_period_marker)
        )

        #Create brace
        brace, brace_text = create_period_brace(
            axes,
            plan.correct_roots()[0],
            student_period
        )

        #Change text of brace if override is provided
        if tex_overide is not None:
            brace_text = create_brace_label(brace, tex_overide)

        #Transform old brace into new, if provided
        if _brace is not None and _brace_text is not None:
            anims = [Transform(_brace, brace),
                Transform(_brace_text, brace_text)]
            # play() takes the animations one by one, not as a list
            self.play(*anims)
        else:
            self.play(
                GrowFromCenter(brace),
                GrowFromCenter(brace_text)
            )

        #return brace
        return brace, brace_text, second_period_marker[0], second_period_marker[1]

    def show_missing_roots(self, axes, missing_points):
        t = create_side_text(axes, "Roots:")
        t.to_edge(LEFT)
        t.next_to(t, UP)
        self.play(Write(t))

        bottom_text = t

        i = 0
        for root, _ in missing_points:
            correct_marker = create_root_marker(
                axes,
                root,
                color=GREEN,
                label=f"x{i}",  # Old label: f"Correct: x={root:.3f}"
                elevated=True
            )

            root_label = create_side_text(axes, f"x{i}={round(root, 2)}")
            root_label.next_to(bottom_text, DOWN)
            root_label.to_edge(LEFT)
            bottom_text = root_label

            self.play(
                GrowFromCenter(correct_marker),
                Write(root_label)
            )
            i += 1
        


    def validate_plan(
        self,
        plan,
        expected_type
    ):
        # expected_type can be one type, or a tuple of types the scene can show
        expected = (expected_type,) if isinstance(expected_type, str) else tuple(expected_type)
        if plan.explanation_type not in expected:
            raise ValueError(
                f"Expected {' or '.join(expected)}"
            )