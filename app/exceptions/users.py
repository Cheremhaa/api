from fastapi.exceptions import HTTPException


class UserEmailExist(HTTPException):
    def __init__(self):
        super().__init__(status_code=400, detail="Данный email уже занят")


class InvalidCredentialsException(HTTPException):
    def __init__(self):
        super().__init__(status_code=401, detail="Неверный email или пароль")


class UserIsNotFound(HTTPException):
    def __init__(self):
        super().__init__(status_code=401, detail="Пользователь не найден")


class UserForbidden(HTTPException):
    def __init__(self):
        super().__init__(status_code=403, detail="Недостаточно прав")
