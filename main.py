from datetime import datetime
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

app = FastAPI(title="Order Management API")

orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"}
]

orders_dict = {order["id"]: order for order in orders_db}

def format_response(status_code: int, message: str, data: dict = None, error: str = None, path: str = "") -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "path": path
        }
    )

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    return format_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Dữ liệu yêu cầu không hợp lệ (Validation Error).",
        error=str(exc.errors()),
        path=request.url.path
    )

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    return format_response(
        status_code=exc.status_code,
        message=exc.detail,
        error=getattr(exc, "error_type", "HTTP Exception"),
        path=request.url.path
    )

@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    return format_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Đã có lỗi hệ thống xảy ra. Vui lòng liên hệ quản trị viên.",
        error="Internal Server Error (OWASP A05)",
        path=request.url.path
    )

@app.delete("/orders/{order_id}")
def cancel_order(order_id: int, request: Request):
    order = orders_dict.get(order_id)
    
    if not order:
        exc = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Đơn hàng không tồn tại trên hệ thống.")
        exc.error_type = "Not Found"
        raise exc
        
    if order["status"] == "DELIVERED":
        exc = HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Hệ thống không cho phép hủy đơn hàng đã giao thành công.")
        exc.error_type = "Bad Request"
        raise exc
        
    order["status"] = "CANCELLED"
    
    return format_response(
        status_code=status.HTTP_200_OK,
        message="Hủy đơn hàng thành công.",
        data={
            "id": order["id"],
            "code": order["code"],
            "status": order["status"]
        },
        path=request.url.path
    )