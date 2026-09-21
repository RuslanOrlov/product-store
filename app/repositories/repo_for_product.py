from decimal import Decimal

from sqlalchemy import String, and_, cast, or_
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.product import Product
from app.schemas.product import (
    ByCategoryFilter,
    CreatedAtFilter,
    CreateOrUpdateProductRequest,
    PriceFilter,
    QuantityFilter,
    UpdateProductRequest,
)


def is_product_exists(
    db: Session, name: str | None = None, id: int | None = None
) -> bool:
    # Проверяем существует ли продукт (товар) с заданным именем И с заданным id
    if name is not None and id is not None:
        return (
            db.query(Product).filter(Product.name == name, Product.id == id).first()
            is not None
        )
    # Проверяем существует ли продукт (товар) с заданным именем
    elif name is not None:
        return get_product_by_name(db, name) is not None
    # Проверяем существует ли продукт (товар) с заданным id
    elif id is not None:
        return get_product_by_id(db, id) is not None
    # Проверяем существует ли хотя бы один продукт (товар) (любое название и любой идентификатор)
    else:
        return db.query(Product.id).first() is not None
        # raise ValueError("It is necessary to provide either a name or a product ID")


def is_product_exists_except_id(db: Session, id: int, name: str) -> bool:
    # Проверяем существует ли продукт (товар) с заданным именем И с другим id
    return (
        db.query(Product).filter(Product.id != id, Product.name == name).first()
        is not None
    )


def create_product(db: Session, dto: CreateOrUpdateProductRequest) -> Product:
    # Создаем новый продукт (товар) и добавляем его в БД
    product = Product(**dto.model_dump())
    db.add(product)
    db.flush()
    db.refresh(product)
    return product


def get_product_by_id(db: Session, id: int) -> Product:
    # Получаем и возвращаем продукт (товар) по идентификатору
    return db.query(Product).filter(Product.id == id).first()


def get_product_by_name(db: Session, name: str) -> Product:
    # Получаем и возвращаем продукт (товар) по наименованию
    return db.query(Product).filter(Product.name == name).first()


def get_all_products(
    db: Session, text: str | None = None, category_name: str | None = None
) -> list[Product]:
    # Формируем общую часть SQL запроса
    stmt = db.query(Product)

    # Присоединяем условие выборки продуктов (товаров) по
    # вхождению поискового значения text в любое поле Product
    if text and text.strip():
        search_value = f"%{text}%"
        stmt = stmt.filter(
            or_(
                cast(Product.id, String).like(search_value),
                Product.name.ilike(search_value),
                Product.description.ilike(search_value),
                cast(Product.price, String).like(search_value),
                cast(Product.quantity, String).like(search_value),
                cast(Product.created_at, String).like(search_value),
                # cast(Product.category_id, String).like(search_value),
            )
        )

    # Присоединяем условие выборки продуктов (товаров)
    # по category_name в связанной сущности Category
    if category_name and category_name.strip():
        stmt = stmt.join(Product.category).filter(
            or_(
                Category.name.ilike(f"%{category_name}%"),
                # Category.description.ilike(f"%{category_name}%"),
            )
        )

    # Возвращаем результат
    return stmt.order_by(Product.id.asc()).all()


def get_all_products_by_fields(
    db: Session,
    name_filter: list[str] | None = None,
    description_filter: list[str] | None = None,
    price_filter: PriceFilter | None = None,
    quantity_filter: QuantityFilter | None = None,
    created_at_filter: CreatedAtFilter | None = None,
    category_filter: ByCategoryFilter | None = None,
) -> list[Product]:
    master_conditions = []

    if name_filter:
        condition_by_name = [Product.name.ilike(f"%{value}%") for value in name_filter]
        master_conditions.append(or_(*condition_by_name))

    if description_filter:
        condition_by_description = [
            Product.description.ilike(f"%{value}%") for value in description_filter
        ]
        master_conditions.append(or_(*condition_by_description))

    if price_filter and price_filter.ranges:
        condition_by_price = [
            and_(Product.price >= start, Product.price <= end)
            for start, end in price_filter.ranges
        ]
        master_conditions.append(or_(*condition_by_price))

    if quantity_filter and quantity_filter.ranges:
        condition_by_quantity = [
            and_(Product.quantity >= start, Product.quantity <= end)
            for start, end in quantity_filter.ranges
        ]
        master_conditions.append(or_(*condition_by_quantity))

    if created_at_filter and created_at_filter.ranges:
        condition_by_created_at = [
            and_(Product.created_at >= start, Product.created_at <= end)
            for start, end in created_at_filter.ranges
        ]
        master_conditions.append(or_(*condition_by_created_at))

    if category_filter and category_filter.ids:
        master_conditions.append(Product.category_id.in_(category_filter.ids))

    return db.query(Product).filter(*master_conditions).order_by(Product.id.asc()).all()


def update_product(db: Session, product: UpdateProductRequest) -> Product:
    # Получаем продукт (товар), который следует изменить
    updated = db.query(Product).filter(Product.id == product.id).first()
    # Изменяем продукт (товар)
    if product.name is not None:
        updated.name = product.name
    if product.description is not None:
        updated.description = product.description
    if product.price is not None:
        updated.price = product.price
    if product.quantity is not None:
        updated.quantity = product.quantity
    if product.category_id is not None:
        updated.category_id = product.category_id
    return updated


def update_product_by_id(
    db: Session, id: int, product: CreateOrUpdateProductRequest
) -> Product:
    # Получаем продукт (товар), который следует изменить
    updated = db.query(Product).filter(Product.id == id).first()
    # Изменяем продукт (товар)
    updated.name = product.name
    updated.description = product.description
    updated.price = product.price
    updated.quantity = product.quantity
    updated.category_id = product.category_id
    return updated


def delete_product(db: Session, id: int) -> Product:
    product = get_product_by_id(db, id)
    db.delete(product)
    return product


def change_price(db: Session, id: int, price: Decimal) -> Product:
    product = db.query(Product).filter(Product.id == id).first()
    product.price = price
    return product


def add_quantity(db: Session, id: int, quantity: int) -> Product:
    product = db.query(Product).filter(Product.id == id).first()
    product.quantity += quantity
    return product


def subtract_quantity(db: Session, id: int, quantity: int) -> Product:
    product = db.query(Product).filter(Product.id == id).first()
    product.quantity -= quantity
    return product
