import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
import hashlib
import hmac
from typing import Any, Iterable, Optional

from user import User, UserRole


class AuthError(Exception):
    """Lỗi xác thực đăng nhập."""


class PermissionDeniedError(Exception):
    """Lỗi thiếu quyền truy cập."""


class AuthService:
    def __init__(self, user_repo: Any) -> None:
        self.user_repo = user_repo
        self.current_user: Optional[User] = None

    @staticmethod
    def hash_password(password: str, salt: str = "") -> str:
        payload = f"{salt}{password}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def _find_user(self, username: str) -> Optional[User]:
        for method_name in ("find_by_username", "get_by_username", "find_user_by_username"):
            fn = getattr(self.user_repo, method_name, None)
            if callable(fn):
                return fn(username)
        raise AttributeError("user_repo thiếu method tìm user theo username.")

    def login(self, username: str, password: str, salt: str = "") -> User:
        normalized_username = (username or "").strip().lower()
        if not normalized_username or not password:
            raise AuthError("Vui lòng nhập đầy đủ username và mật khẩu.")

        user = self._find_user(normalized_username)
        if user is None:
            raise AuthError("Tài khoản không tồn tại.")

        if not user.is_active:
            raise AuthError("Tài khoản đã bị khóa hoặc ngừng hoạt động.")

        computed_hash = self.hash_password(password, salt=salt)
        if not hmac.compare_digest(computed_hash, user.password_hash):
            raise AuthError("Mật khẩu không chính xác.")

        self.current_user = user
        return user

    def logout(self) -> None:
        self.current_user = None

    @staticmethod
    def _normalize_roles(allowed_roles: Iterable[UserRole | str]) -> set[UserRole]:
        roles: set[UserRole] = set()
        for role in allowed_roles:
            roles.add(role if isinstance(role, UserRole) else UserRole(str(role).strip().lower()))
        return roles

    def has_role(self, allowed_roles: Iterable[UserRole | str]) -> bool:
        if self.current_user is None:
            return False
        return self.current_user.role in self._normalize_roles(allowed_roles)

    def require_role(self, allowed_roles: Iterable[UserRole | str]) -> bool:
        if self.current_user is None:
            raise AuthError("Bạn chưa đăng nhập.")
        if not self.has_role(allowed_roles):
            raise PermissionDeniedError("Bạn không có quyền thực hiện thao tác này.")
        return True