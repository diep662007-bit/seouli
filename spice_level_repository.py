from typing import Dict, List, Optional

from THUCJTHE import SpiceLevel


class SpiceLevelRepository:
    """Quản lý lưu trữ và truy vấn các cấp độ cay (SpiceLevel)."""

    def __init__(self, initial_levels: Optional[List[SpiceLevel]] = None) -> None:
        self._items: Dict[int, SpiceLevel] = {}
        self._next_id: int = 1
        if initial_levels:
            for level in initial_levels:
                self.add(level)

    def add(self, spice_level: SpiceLevel) -> SpiceLevel:
        if spice_level.id is None:
            spice_level.id = self._next_id
            self._next_id += 1
        elif spice_level.id in self._items:
            raise ValueError(f"Cấp độ cay với id={spice_level.id} đã tồn tại.")
        else:
            self._next_id = max(self._next_id, spice_level.id + 1)

        self._items[spice_level.id] = spice_level
        return spice_level

    def get_by_id(self, spice_level_id: int) -> Optional[SpiceLevel]:
        return self._items.get(spice_level_id)

    def get_by_code(self, code: str) -> Optional[SpiceLevel]:
        normalized = code.strip().upper()
        for item in self._items.values():
            if item.code.strip().upper() == normalized:
                return item
        return None

    def get_all(self) -> List[SpiceLevel]:
        return list(self._items.values())

    def update(self, spice_level: SpiceLevel) -> SpiceLevel:
        if spice_level.id is None or spice_level.id not in self._items:
            raise KeyError(f"Không tìm thấy cấp độ cay với id={spice_level.id}.")
        self._items[spice_level.id] = spice_level
        return spice_level

    def delete(self, spice_level_id: int) -> bool:
        if spice_level_id not in self._items:
            return False
        del self._items[spice_level_id]
        return True