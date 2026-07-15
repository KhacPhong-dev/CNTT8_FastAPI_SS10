"""
================ PHÂN TÍCH BÀI TOÁN ================

Input:
- warehouse_code: Mã kho vận.
- location: Vị trí kho.

Output:
- Thành công:
    + Status Code: 201 Created.
    + Trả về thông tin phiếu kho vừa tạo.

- Thất bại:
    + Status Code: 400 Bad Request.
    + Thông báo:
      "Mã kho vận đã tồn tại trên hệ thống, không thể tạo trùng"

Thuật toán:

1. Mở Session kết nối MySQL.
2. Nhận warehouse_code và location.
3. Thực hiện SELECT bằng .filter().first() để kiểm tra warehouse_code.
4. Nếu warehouse_code đã tồn tại:
      -> Trả về HTTPException 400.
5. Nếu warehouse_code chưa tồn tại:
      -> Tạo đối tượng InventoryModel.
      -> db.add()
      -> db.commit()
      -> db.refresh()
6. Trả về 201 Created.
7. Đóng Session.

=============== ĐỀ XUẤT GIẢI PHÁP ===============

- Thực hiện truy vấn SELECT trước khi INSERT.
- Dùng .filter().first() để kiểm tra warehouse_code đã tồn tại hay chưa.
- Nếu đã tồn tại thì trả về HTTPException(status_code=400).
- Nếu chưa tồn tại thì thêm dữ liệu bằng db.add() và db.commit().
- Luôn đóng Session bằng db.close() trong finally để giải phóng kết nối.

=================================================
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


class InventoryModel(Base):
    __tablename__ = "inventories"

    id = Column(Integer, primary_key=True)
    warehouse_code = Column(String(50), unique=True, nullable=False)
    location = Column(String(100), nullable=False)


class InventoryCreate(BaseModel):
    warehouse_code: str
    location: str


app = FastAPI()


@app.post("/inventories", status_code=status.HTTP_201_CREATED)
def create_inventory(inventory: InventoryCreate):
    db = SessionLocal()

    try:
        existing_inventory = (
            db.query(InventoryModel)
            .filter(
                InventoryModel.warehouse_code == inventory.warehouse_code
            )
            .first()
        )

        if existing_inventory:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã kho vận đã tồn tại trên hệ thống, không thể tạo trùng"
            )

        new_inventory = InventoryModel(
            warehouse_code=inventory.warehouse_code,
            location=inventory.location
        )

        db.add(new_inventory)
        db.commit()
        db.refresh(new_inventory)

        return {
            "message": "Tạo phiếu kho vận thành công",
            "data": {
                "id": new_inventory.id,
                "warehouse_code": new_inventory.warehouse_code,
                "location": new_inventory.location
            }
        }

    finally:
        db.close()