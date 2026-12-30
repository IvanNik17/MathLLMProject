from math_helper.answer_parser import AnswerParser
from math_helper.math_problem_parser import MathProblemParser
from visualize.manim_renderer import ManimRenderer
from llm.llm_explainer import LLMExplainer
import os

import math_helper.math_problem_parser

print(math_helper.math_problem_parser.__file__)

expression =  "2.9*x^5 + 2.1*x^4 -6.1*x^3 - 2.9*x^2 + 2.71*x + 0.3"

student_answer = "0, 2, -1, 4"
student_period = "0"

llm = LLMExplainer(
        base_url="https://app-mathllm.cloud.sdu.dk/api",
        api_key=os.environ["MATHLLM_API_KEY"],
        model="mistral:latest"
    )


answer_parser = AnswerParser()

student_roots = answer_parser.parse_roots(
    student_answer
)

plan = MathProblemParser.parse_periodic_equation(expression, student_roots)
print(plan)


renderer = ManimRenderer()

renderer.render(plan)

# plan = MathProblemParser.parse_periodic_equation(
#     expression,
#     student_roots
# )


# print()
# print("Plan before LLM:")
# print(plan)