from dataclasses import dataclass

from dto.base import ToDictMixin


@dataclass(frozen=True, slots=True)
class SampleDTO(ToDictMixin):
    title: str
    count: int
    nested: dict[str, str] | None = None


class TestToDictMixin:
    def test_to_dict_returns_values_for_all_slots(self):
        dto = SampleDTO(title="Sample", count=2, nested={"key": "value"})

        assert dto.to_dict() == {
            "title": "Sample",
            "count": 2,
            "nested": {"key": "value"},
        }

    def test_to_dict_keeps_nested_values_without_copying(self):
        nested = {"key": "value"}
        dto = SampleDTO(title="Sample", count=2, nested=nested)

        result = dto.to_dict()

        assert result["nested"] is nested

    def test_to_dict_returns_a_new_mapping_on_each_call(self):
        dto = SampleDTO(title="Sample", count=2)

        first = dto.to_dict()
        second = dto.to_dict()

        assert first == second
        assert first is not second
