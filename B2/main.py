from fastapi import FastAPI, HTTPException, status
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class OrderModel(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    customer_name = Column(String(100))
    total_price = Column(Integer)


app = FastAPI()


@app.get("/orders/{order_id}")
def get_order_detail(order_id: int):
    db = SessionLocal()

    try:
        # Thay .one() bằng .first()
        order = (
            db.query(OrderModel)
            .filter(OrderModel.id == order_id)
            .first()
        )

        if order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found"
            )

        return {
            "id": order.id,
            "customer": order.customer_name,
            "total_price": order.total_price
        }

    finally:
        db.close()


"""
======================== TEST CASE ========================

Test Case 1: Đơn hàng tồn tại
-----------------------------
Request:
GET /orders/1

Kết quả mong đợi:
Status Code: 200 OK

Response:
{
    "id": 1,
    "customer": "Nguyen Van A",
    "total_price": 500000
}

-----------------------------------------------------------

Test Case 2: Đơn hàng không tồn tại (Edge Case)
-----------------------------------------------
Request:
GET /orders/999

Kết quả mong đợi:
Status Code: 404 Not Found

Response:
{
    "detail": "Order not found"
}

Không được trả về:
- 500 Internal Server Error
- Stack Trace
- Đường dẫn thư mục dự án
- Thông tin cấu trúc database

===========================================================
"""