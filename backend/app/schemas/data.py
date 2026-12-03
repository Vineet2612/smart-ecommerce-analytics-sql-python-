from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Login(Input):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class Register(Login):
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    city: str = Field(min_length=1, max_length=80)
    state: str = Field(min_length=1, max_length=80)

    @field_validator("password")
    @classmethod
    def strong(cls, value):
        if (
            len(value) < 10
            or not any(c.islower() for c in value)
            or not any(c.isupper() for c in value)
            or not any(c.isdigit() for c in value)
        ):
            raise ValueError(
                "Use 10+ characters with uppercase, lowercase and a number."
            )
        return value


class Qty(Input):
    quantity: int = Field(ge=1, le=99, strict=True)


class Add(Qty):
    product_id: int = Field(gt=0)


class Event(Input):
    product_id: int = Field(gt=0)
    kind: Literal["view", "recommendation_impression", "recommendation_click"]
    impression_id: int | None = None


class Product(Input):
    product_code: str = Field(min_length=1, max_length=20)
    product_name: str = Field(min_length=1, max_length=150)
    category_id: int = Field(gt=0)
    description: str = Field(max_length=500)
    unit_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    unit_cost: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    stock_quantity: int = Field(ge=0, le=1000000)
    is_active: bool = True


class Status(Input):
    status: Literal["confirmed", "shipped", "delivered", "cancelled"]


class User(BaseModel):
    customer_id: int
    first_name: str
    last_name: str
    email: str
    city: str
    state: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: User


class ProductOut(BaseModel):
    product_id: int
    product_code: str
    product_name: str
    category_id: int
    description: str | None
    unit_price: Decimal
    stock_quantity: int
    is_active: bool
    created_at: datetime


class Page(BaseModel):
    items: list[ProductOut]
    total: int
    page: int
    size: int


class Category(BaseModel):
    category_id: int
    category_name: str
    description: str | None


class CartItem(BaseModel):
    id: int
    product_id: int
    product_name: str
    unit_price: Decimal
    quantity: int
    stock_quantity: int


class CartOut(BaseModel):
    items: list[CartItem]
    total: Decimal


class OrderItem(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal
    discount_amount: Decimal


class OrderOut(BaseModel):
    order_id: int
    order_number: str
    status: str
    order_date: datetime
    total: Decimal
    items: list[OrderItem]


class OrdersOut(BaseModel):
    items: list[OrderOut]
    total: int
    page: int
    size: int


class RecOut(ProductOut):
    reason: str


class EventOut(BaseModel):
    id: int


class Message(BaseModel):
    message: str
