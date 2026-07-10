from fastapi.exceptions import HTTPException


class InviteLimitExceeded(HTTPException):
    def __init__(self):
        super().__init__(status_code=400, detail="Превышен лимит инвайтов для компании")


class InviteNotFound(HTTPException):
    def __init__(self):
        super().__init__(status_code=404, detail="Инвайт не найден")


class InviteForbidden(HTTPException):
    def __init__(self):
        super().__init__(status_code=403, detail="Недостаточно прав для операции с инвайтом")
