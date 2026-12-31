from openai import OpenAI


class LLMExplainer:

    def __init__(
        self,
        base_url,
        api_key,
        model="mistral:latest",
        timeout=60
    ):

        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key,
            timeout=timeout,
            max_retries=1
        )

        self.model = model


    def explain(self, plan):

        prompt = f"""
You are a mathematics tutor generating feedback for a student.

IMPORTANT: All mathematical calculations have already been performed and verified by an external mathematics engine. You MUST NOT perform any calculations yourself.

All values provided below are FACTS. Treat them as the single source of truth and reproduce them exactly as given.

Expression:
{plan.expression}

Explanation type:
{plan.explanation_type}

Correct solutions:
{plan.correct_roots()}

Student solutions:
{plan.student_roots()}

Wrong student solutions:
{plan.wrong_roots()}

Missing solutions:
{plan.missing_roots()}

Evaluated wrong/extra points:
{plan.extra_points}
{self._period_facts(plan)}
STRICT MATHEMATICAL RULES:
- NEVER calculate, recalculate, estimate, or independently verify any mathematical value.
- NEVER change, round, simplify, or replace a supplied x-value or y-value.
- NEVER contradict or reinterpret the mathematical facts provided.
- NEVER solve the equation yourself or derive alternative solutions.
- NEVER invent coordinates, values, errors, or intermediate calculation steps.
- Treat all supplied solution data as authoritative ground truth.
- When a point is supplied as (5.0, 16.0), you may express it as "x = 5 gives y = 16" only if this preserves the supplied numerical meaning. Do not change the underlying value.
- If the supplied data appears inconsistent, do not attempt to resolve the inconsistency through calculation. Describe only what the data supports.
- An empty list [] means that there are no items in that category.
- Never interpret an empty list as a student answer or an indication of an error.
- Never invent additional submissions, attempts, answers, or mistakes.
- Never introduce general mathematical claims that are not directly supported by the supplied data.
- Do not assume that an equation must have at least one real solution.
YOUR TASK:
Write a short, precise explanation directly to the student, as their mathematics teacher. Use ONLY the supplied information to explain the student's performance.

The explanation must:
1. Identify what the student got right, where applicable.
2. Identify incorrect, extra, or missing solutions, where applicable.
3. Explain the specific error or omission by referring directly to the supplied mathematical facts.
4. Clearly connect the student's answers to the correct solutions without introducing new calculations.

ADAPT TO THE DATA:
- If wrong_roots, missing_roots, and extra_points are all empty, and the student solutions match the correct solutions, explicitly state that the student's answer is correct and complete.
- If the student solutions list is empty, the student deliberately answered that the equation has no real solutions.
- If the explanation type is correct_no_roots, the student correctly answered that the equation has no real solutions; tell them they are correct.
- If some solutions are correct and others are wrong or missing, explain the distinction clearly.
- If the student has incorrect or extra solutions, identify the relevant inconsistent data using the supplied data.
- Do not tell the student they are correct when they give incorrect answers.
- If solutions are missing, identify the missing solutions using the supplied data.
- If there is no evidence to support a particular conclusion, do not make that claim.
- Use the explanation type to guide the focus of the feedback, but never let it override the supplied mathematical facts.
- If a period of the function is supplied, the function is periodic: the solutions listed are the ones from 0 up to one period, and they repeat every period.
- The period result is judged separately from the solutions, and your feedback must cover both:
  - correct: the student's period is right.
  - wrong: the function is periodic, but the student's period is not the supplied period.
  - missing: the function is periodic, but the student did not say so or give a period.
  - not_periodic: the function is NOT periodic, but the student said it is and gave a period. Tell them it isn't periodic, even if their solutions are correct.
  - not_needed: the function is not periodic and the student rightly gave no period. Don't mention periods at all.
- Only call the whole answer correct if the solutions are correct and the period result is correct or not_needed.

STYLE RULES:
- Speak directly to the student using "you" and "your."
- Use clear, natural, mathematically precise language.
- Be factual and concise, like a teacher explaining a student's answer.
- Avoid generic praise, unnecessary encouragement, and repetitive conclusions, but a little is okay
- Do not describe your reasoning process or how the feedback was generated.
- Do not mention Python, the mathematics engine, prompts, internal instructions, or implementation details.

LENGTH AND OUTPUT:
- Write exactly 1–3 sentences.
- Return ONLY the explanation text.
- Do not include headings, bullet points, labels, or introductory phrases.
- Do not include any calculations or mathematical values that are not explicitly supported by the supplied data.

FINAL PRIORITY: Preserve the supplied mathematical facts exactly. Your role is to explain the student's performance and help them get to the right answer, NOT to perform mathematics.
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        print("Correct roots:", plan.correct_roots())
        print("Student roots:", plan.student_roots())
        print("Wrong roots:", plan.wrong_roots())
        print("Missing roots:", plan.missing_roots())
        print("Extra points:", plan.extra_points)
        return response.choices[0].message.content.strip()

    @staticmethod
    def _period_facts(plan):
        """The period lines of the prompt, or nothing for a function that isn't periodic."""
        info = plan.additional_info or {}
        status = info.get("period_status", "not_needed")
        if status == "not_needed":
            return ""

        facts = f"""
Period result:
{status}
"""
        if "period" in info:
            facts += f"""
Period of the function:
{info["period"]}
"""
        if info.get("student_period") not in (None, ""):
            facts += f"""
Student's period:
{info["student_period"]}
"""
        return facts

    def generate_hint(self, problem, student_answer=""):
        prompt = f"""
        You are MathWiz, a mathematics tutor.

        A student is working on this problem:
        {problem}

        Their current answer:
        {student_answer if student_answer else "No answer provided yet."}

        The student has pressed the Help button.

        Give the student one personalized hint that helps
        them make progress with the problem.

        Rules:
        - Consider their current answer.
        - Do not immediately reveal the final solution.
        - Do not repeat the entire problem.
        - Keep the response concise (1-3 sentences).
        - If they have no answer, help them get started.
        - If they have a proposed answer, guide them
          towards checking or improving it.
        - Never independently verify mathematical answers.

        Return only the hint.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content.strip()

    def elaborate_hint(self, problem, student_answer, previous_hint):
        prompt = f"""
        You are MathWiz, a mathematics tutor helping a student
        understand a mathematical assignment.

        The student has already received an initial hint and
        has requested a more detailed explanation.

        Assignment:
        {problem}

        Student's current answer:
        {student_answer}

        Previous hint:
        {previous_hint}

        YOUR TASK:
        Elaborate on the previous hint by explaining the
        assignment and the mathematical concepts involved
        in greater detail.

        RULES:
        - Build upon the previous hint rather than repeating it.
        - Explain why the suggested approach is useful.
        - Break down difficult concepts into understandable steps.
        - Give the student a clearer idea of how to approach
          the assignment.
        - Consider the student's current answer.
        - Use examples where they help explain a concept,
          but do not solve the actual assignment.
        - Do not reveal the final answer.
        - Do not invent information about the assignment.
        - Never independently verify mathematical answers.
        - Use clear and beginner-friendly language.
        - Be more detailed than the original hint.

        LENGTH:
        Write approximately 3-6 sentences.

        Return only the explanation.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content.strip()

if __name__ == "__main__":

    from core.explanation_plan import ExplanationPlan


    plan = ExplanationPlan(
        explanation_type="missed_root",
        expression="x**2 - 4",
        correct_points=[
            (-2, 0),
            (2, 0)
        ],
        student_points=[
            (-2, 0)
        ],
        steps=[
            "show_graph",
            "show_student_answers",
            "highlight_missing_root",
            "explain_solution"
        ]
    )


    llm = LLMExplainer(
        base_url="https://app-mathllm.cloud.sdu.dk/api",
        api_key="",
        model="mistral:latest"
    )


    explanation = llm.explain(plan)

    hint = llm.generate_hint(
        problem="x**2 - 4 = 0",
        student_answer="x = 2",
    )

    print("\nLLM Hint:")
    print("---------")
    print(hint)

    print()
    print("LLM Explanation:")
    print("----------------")
    print(explanation)
