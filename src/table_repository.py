from typing import Dict, List, Optional

from table import Table, TableStatus


class TableRepository:
    """Quản lý lưu trữ và truy vấn thông tin bàn ăn (Table)."""

    def __init__(self, initial_tables: Optional[List[Table]] = None) -> None:
        self._items: Dict[int, Table] = {}
        self._next_id: int = 1
        if initial_tables:
            for item in initial_tables:
                self.add(item)

    def add(self, table: Table) -> Table:
        if table.id in self._items:
            raise ValueError(f"Bàn với id={table.id} đã tồn tại.")
        self._items[table.id] = table
        self._next_id = max(self._next_id, table.id + 1)
        return table

    def next_id(self) -> int:
        while self._next_id in self._items:
            self._next_id += 1
        return self._next_id

    def get_by_id(self, table_id: int) -> Optional[Table]:
        return self._items.get(table_id)

    def get_all(self, only_active: bool = False) -> List[Table]:
        tables = list(self._items.values())
        if only_active:
            tables = [t for t in tables if t.is_active]
        return tables

    def get_by_status(self, status: TableStatus, only_active: bool = True) -> List[Table]:
        target_value = status.value if isinstance(status, TableStatus) else status
        return [
            t for t in self._items.values()
            if t.status.value == target_value and (not only_active or t.is_active)
        ]

    def update(self, table: Table) -> Table:
        if table.id not in self._items:
            raise KeyError(f"Không tìm thấy bàn với id={table.id}.")
        self._items[table.id] = table
        return table

    def delete(self, table_id: int) -> bool:
        if table_id not in self._items:
            return False
        del self._items[table_id]
        return True