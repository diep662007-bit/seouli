class RepositoryError(Exception):
    """Lỗi cơ sở cho tầng Repository."""


class DuplicateEntityError(RepositoryError, ValueError):
    """Xảy ra khi thêm thực thể bị trùng định danh (id hoặc khóa duy nhất)."""


class EntityNotFoundError(RepositoryError, KeyError):
    """Xảy ra khi cập nhật hoặc thao tác trên thực thể không tồn tại."""


class InvalidEntityError(RepositoryError, ValueError):
    """Xảy ra khi dữ liệu đầu vào hoặc tham số truy vấn không hợp lệ."""