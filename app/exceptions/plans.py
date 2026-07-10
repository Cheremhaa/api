from fastapi.exceptions import HTTPException


class PlanNotFound(HTTPException):
    def __init__(self):
        super().__init__(status_code=404, detail="План не найден")
