from typing import Dict, List, Optional

from exceptions import DuplicateEntityError, EntityNotFoundError, InvalidEntityError
from user import User


class UserRepository:
    """Quản lý lưu trữ và truy vấn thông tin người dùng (User)."""

    def __init__(self, initial_users: Optional[List[User]] = None) -> None:
        self._items: Dict[int, User] = {}
        self._next_id: int = 1
        if initial_users:
            for item in initial_users:
                self.add(item)

    def add(self, user: User) -> User:
        user_id = getattr(user, "id", None)
        if user_id is None:
            user.id = self._next_id
            user_id = self._next_id
            self._next_id += 1
        elif not isinstance(user_id, int) or user_id <= 0:
            raise InvalidEntityError("ID người dùng phải là số nguyên dương.")
        elif user_id in self._items:
            raise DuplicateEntityError(f"Người dùng với id={user_id} đã tồn tại.")
        else:
            self._next_id = max(self._next_id, user_id + 1)

        self._items[user_id] = user
        return user

    def next_id(self) -> int:
        while self._next_id in self._items:
            self._next_id += 1
        return self._next_id

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self._items.get(user_id)

    def get_by_username(self, username: str) -> Optional[User]:
        normalized = username.strip().lower()
        for item in self._items.values():
            item_username = getattr(item, "username", None)
            if isinstance(item_username, str) and item_username.strip().lower() == normalized:
                return item
        return None

    def get_all(self) -> List[User]:
        return list(self._items.values())

    def update(self, user: User) -> User:
        user_id = getattr(user, "id", None)
        if user_id is None or not isinstance(user_id, int) or user_id <= 0:
            raise InvalidEntityError("ID người dùng phải là số nguyên dương.")
        if user_id not in self._items:
            raise EntityNotFoundError(f"Không tìm thấy người dùng với id={user_id}.")
        self._items[user_id] = user
        return user

    def delete(self, user_id: int) -> bool:
        if user_id not in self._items:
            return False
        del self._items[user_id]
        return True