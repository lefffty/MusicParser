from typing import MutableMapping, Any


class ToDictMixin:
    def to_dict(self) -> MutableMapping[str, Any]:
        return {
            attr_name: getattr(self, attr_name)
            for attr_name in self.__slots__
        }
