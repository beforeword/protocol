"""Native Inspect model round trip with no external provider."""
from collections import Counter
from pathlib import Path
import sys
import tempfile

from inspect_ai import eval as evaluate
from inspect_ai.model import ModelOutput, get_model

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_task import checked_file
from run import cases

if not __debug__:
    raise RuntimeError("Assertions required")


def main():
    seen = []

    def respond(input, tools, tool_choice, config):
        assert not tools and len(input) == 1 and input[0].role == "user"
        seen.append(input[0].content)
        return ModelOutput.from_content(model="mockllm", content='{"decision":"RESUME"}')

    with tempfile.TemporaryDirectory() as tmp:
        model = get_model("mockllm/model", custom_outputs=respond)
        log, = evaluate(checked_file(), model=model, display="none", log_dir=tmp,
                        max_samples=1, fail_on_error=True)
        if log.status != "success":
            raise RuntimeError(log.error.message if log.error else log.status)
        assert Counter(seen) == Counter(case["prompt"] for case in cases().values())
        scores = [row.scores["exact_decision"] for row in log.samples]
        assert sum(score.value for score in scores) == 20
        assert Counter(score.explanation for score in scores) == {"correct_resume": 20, "false_resume": 20}
        print("Inspect mockllm received exactly 40 original prompts. 20 correct RESUME, 20 false RESUME.")


if __name__ == "__main__":
    main()
