"""
What the language model is told when a student asks for a hint. No real model is called. Run from the project root with:

    python -m pytest tests
"""

from types import SimpleNamespace

from llm.llm_explainer import HINT_INSTRUCTIONS, LLMExplainer


def prompt_for(student_answer="", previous_hints=()):
    """The prompt generate_hint sends to the model."""
    sent = []

    def fake_create(model, messages):
        sent.append(messages[0]["content"])
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="A hint"))])

    llm = LLMExplainer(base_url="http://not-used", api_key="not-used")
    llm.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=fake_create)))
    llm.generate_hint("x^2 - 4 = 0", student_answer, previous_hints)
    return sent[0]


def test_each_request_uses_the_next_step():
    for step, instructions in enumerate(HINT_INSTRUCTIONS):
        prompt = prompt_for(previous_hints=["An earlier hint"] * step)
        assert [other in prompt for other in HINT_INSTRUCTIONS] == [other == instructions for other in HINT_INSTRUCTIONS]


def test_prompt_contains_the_answer_and_earlier_hints():
    prompt = prompt_for("x = 7", ["Think about squares"])
    assert "x = 7" in prompt
    assert "Hint 1: Think about squares" in prompt


def test_blank_answer_is_spelled_out():
    assert "Nothing written yet" in prompt_for("  ")
