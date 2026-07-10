from fastapi.exceptions import HTTPException


class DraftRegistrationNotFoundException(HTTPException):
    def __init__(self):
        super().__init__(status_code=404, detail="Черновик регистрации не найден")
