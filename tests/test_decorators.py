"""Тесты для декораторов из пакета storecli.decorators."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from storecli.decorators import count_calls, retry

class TestDecorators(unittest.TestCase):
    """Проверка декораторов count_calls и retry."""

    def test_count_calls(self) -> None:
        @count_calls
        def sample(x: int) -> int:
            return x + 1

        self.assertEqual(sample(1), 2)
        self.assertEqual(sample(2), 3)
        self.assertEqual(sample.call_count, 2)

    def test_retry_succeeds_after_failure(self) -> None:
        state = {"attempts": 0}

        @retry(times=3)
        def flaky() -> str:
            state["attempts"] += 1
            if state["attempts"] < 2:
                raise ValueError("temporary error")
            return "ok"

        self.assertEqual(flaky(), "ok")
        self.assertEqual(state["attempts"], 2)

if __name__ == "__main__":
    unittest.main()
