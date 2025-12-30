from fastapi.responses import JSONResponse
from typing import Any, Optional

def success_response(data):
    if hasattr(data, "__dict__"):
        data = {
            c.name: getattr(data, c.name)
            for c in data.__table__.columns
        }

    return JSONResponse({
        "success": True,
        "data": data
    })


def error_response(message: str = "Error", status_code: int = 400, data: Optional[Any] = None) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "message": message,
            "data": data
        }
    )
