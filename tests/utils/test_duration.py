import pytest

from datetime import time

from utils.duration import parse_string_to_duration, DEFAULT_DURATION


class TestDuration:
    @pytest.mark.parametrize(
        argnames=["duration_str", "expected_result"],
        argvalues=[
            ("01:23", time(hour=0, minute=1, second=23)),
            ("11:23", time(hour=0, minute=11, second=23)),
            ("01:11:23", time(hour=1, minute=11, second=23)),
            ("11:11:23", time(hour=11, minute=11, second=23)),
            ("1y:11:23", DEFAULT_DURATION),
            ("11:1y:23", DEFAULT_DURATION),
            ("11:11:2y", DEFAULT_DURATION),
        ]
    )
    def test_parse_string_to_duration(self, duration_str: str, expected_result):
        result = parse_string_to_duration(duration_str)
        expected_result == result
