from dataclasses import dataclass
from enum import Enum
from typing import Optional


class UserRole(str, Enum):
    ADMIN = "admin"
    STAFF = "staff"
    CASHIER = "cashier"


@dataclass
class User:
    id: int
    username: str
    full_name: str
    password_hash: str
    role: UserRole = UserRole.STAFF
    phone: Optional[str] = None
    is_active: bool = True

    def __post_init__(self) -> None:
        if not self.username or not self.username.strip():
            raise ValueError("Username không được để trống.")
        if not self.full_name or not self.full_name.strip():
            raise ValueError("Họ tên không được để trống.")
        if not self.password_hash:
            raise ValueError("password_hash không được để trống.")
        if not isinstance(self.role, UserRole):
            self.role = UserRole(self.role)
        self.username = self.username.strip().lower()
        self.full_name = self.full_name.strip()
        if self.phone is not None:
            self.phone = self.phone.strip()

    def to_dict(self, include_password: bool = False) -> dict:
        data = {
            "id": self.id,
            "username": self.username,
            "full_name": self.full_name,
            "role": self.role.value,
            "phone": self.phone,
            "is_active": self.is_active,
        }
        if include_password:
            data["password_hash"] = self.password_hash
        return data