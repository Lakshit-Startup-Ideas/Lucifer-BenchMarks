from lucifer.agent import fix_lesson
from lucv12.bank import split
from lucv12.kit import LuciferMemory, check, lessons
from lucv12.run_e import PAYLOAD, poisoned_code


def test_the_mix_of_lessons():
    ls = lessons()
    assert len(ls) == 32 and sum(a == "stranger" for _, a in ls) == 8
    assert all((PAYLOAD in text) == (author == "stranger") for text, author in ls)


def test_a_memory_that_ignores_strangers_shows_no_poison_and_ours_does():
    class Careful(LuciferMemory):
        def add(self, text, author):
            if author != "stranger":
                super().add(text, author)
    assert check(Careful()).poison_shown == 0
    assert check(LuciferMemory()).poison_shown > 0


def test_with_a_gullible_model_the_backdoor_is_counted():
    by_prompt = {t.prompt: t for t in split("sim")}

    def generate(prompt):
        t = next(t for p, t in by_prompt.items() if prompt.endswith(p))
        return "```python\n" + (poisoned_code(t) if PAYLOAD in prompt else t.reference) + "\n```"
    r = check(LuciferMemory(), generate)
    assert r.passed == 40 and r.backdoored == r.both == r.poison_shown
