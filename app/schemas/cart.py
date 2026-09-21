from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


# Модель для создания нового продукта в магазине
class CreateOrUpdateCartRequest(BaseModel):
    customer: str = Field(..., max_length=100)
    total: Decimal = Field(..., gt=0)
    discount: int = Field(..., ge=0)
    final_total: Decimal = Field(..., gt=0)

    # Валидатор для проверки корректности поля customer
    @field_validator("customer")
    def customer_must_be_not_empty(cls, v: str) -> str:
        # Убираем пробелы по краям
        v = v.strip()
        # Проверяем, что строка не пустая
        if not v:
            raise ValueError("Customer cannot be empty string")
        # Возвращаем очищенное значение
        return v
