from fastapi import FastAPI, status
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/ecommerce_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ProductModel(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)


class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float


app = FastAPI()


@app.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate):
    db = SessionLocal()

    try:
        new_product = ProductModel(
            sku=product.sku,
            name=product.name,
            price=product.price
        )

        db.add(new_product)
        db.commit()              # Test case 1: nếu bỏ dòng này thì dữ liệu sẽ không được lưu vào MySQL
        db.refresh(new_product)

        return {
            "message": "Product created successfully",
            "data": {
                "id": new_product.id,
                "sku": new_product.sku,
                "name": new_product.name,
                "price": new_product.price
            }
        }

    finally:
        db.close()               # Test case 2: nếu bỏ dòng này, Session không được đóng, dễ gây đầy Connection Pool


"""
======================== TEST CASE ========================

Test Case 1: Kiểm tra lưu dữ liệu
---------------------------------
Request:
POST /products

{
    "sku": "SP001",
    "name": "Laptop Dell",
    "price": 1500
}

Kết quả mong đợi:
- Status Code: 201 Created
- Dữ liệu được lưu vào bảng products.

Kiểm tra:
SELECT * FROM products;

-----------------------------------------------------------

Test Case 2: Kiểm tra đóng Session
----------------------------------
Gửi nhiều request liên tiếp:

{
    "sku": "SP002",
    "name": "Mouse",
    "price": 20
}

{
    "sku": "SP003",
    "name": "Keyboard",
    "price": 30
}

{
    "sku": "SP004",
    "name": "Monitor",
    "price": 250
}

Kết quả mong đợi:
- Session được đóng sau mỗi request.
- Connection được trả về Connection Pool.
- Không xảy ra lỗi "Too many connections".

===========================================================
"""