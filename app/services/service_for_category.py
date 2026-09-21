from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.repositories import repo_for_category as category_repository
from app.schemas.category import (
    CreateOrUpdateCategoryRequest,
    GetCategory,
    UpdateCategoryRequest,
)

# from app.repositories import product as product_repository


def get_all_categories(db: Session, text: str | None = None) -> list[GetCategory]:
    # Вернуть все категории
    return category_repository.get_all_categories(db, text)


def get_all_categories_by_fields(
    db: Session,
    name_filter: list[str] | None = None,
    description_filter: list[str] | None = None,
) -> list[GetCategory]:
    # Вернуть все категории в соответствии с фильтром
    return category_repository.get_all_categories_by_fields(
        db, name_filter, description_filter
    )


def create_category(db: Session, dto: CreateOrUpdateCategoryRequest) -> GetCategory:
    # Проверить, есть ли категория с таким наименованием
    if category_repository.is_category_exists(db=db, name=dto.name):
        # Если категория уже есть, выбрасываем исключение
        raise HTTPException(
            status_code=409, detail=f"Category '{dto.name}' already exists."
        )

    # Иначе создать категорию
    category = category_repository.create_category(db, dto)
    db.commit()

    # Вернуть новую категорию
    return category


def update_category(db: Session, category: UpdateCategoryRequest) -> GetCategory:
    # Проверить, есть ли категория с таким id
    if not category_repository.is_category_exists(db=db, id=category.id):
        # Если категория отсутствует, выбрасываем исключение
        raise HTTPException(
            status_code=404,
            detail=f"Category with expected id '{category.id}' does not exist.",
        )
    # Проверить, есть ли категория с заданным названием, но с другим id
    if category.name and category_repository.is_category_exists_except_id(
        db=db, id=category.id, name=category.name
    ):
        # Если категория с таким названием уже принадлежит другому id, выбрасываем исключение
        raise HTTPException(
            status_code=409,
            detail=f"Category with given name '{category.name}' already exists with different id.",
        )

    # Иначе обновить категорию
    updated = category_repository.update_category(db, category)
    db.commit()

    # Вернуть измененную категорию
    return updated


def delete_all_products(db: Session, id: int) -> GetCategory:
    # Проверить, есть ли категория с таким id
    if not category_repository.is_category_exists(db=db, id=id):
        # Если категория отсутствует, выбрасываем исключение
        raise HTTPException(
            status_code=404,
            detail=f"Category with expected id '{id}' does not exist.",
        )

    # Иначе удалить из категории все продукты
    category = category_repository.delete_all_products(db, id)
    db.commit()
    db.refresh(category)

    # Вернуть измененную категорию
    return category


def update_category_by_id(
    db: Session, id: int, category: CreateOrUpdateCategoryRequest
) -> GetCategory:
    # Проверить, есть ли категория с таким id
    if not category_repository.is_category_exists(db=db, id=id):
        # Если категория отсутствует, выбрасываем исключение
        raise HTTPException(
            status_code=404,
            detail=f"Category with given id '{id}' does not exist.",
        )
    # Проверить, есть ли категория с заданным названием, но с другим id
    if category_repository.is_category_exists_except_id(
        db=db, id=id, name=category.name
    ):
        # Если категория с таким названием уже принадлежит другому id, выбрасываем исключение
        raise HTTPException(
            status_code=409,
            detail=f"Category with given name '{category.name}' already exists with different id.",
        )

    # Иначе обновить категорию
    updated = category_repository.update_category_by_id(db, id, category)
    db.commit()

    # Вернуть измененную категорию
    return updated


def delete_category(db: Session, id: int) -> dict[str, str]:
    # Получить категорию по id
    category = get_category_by_id(db, id)
    # Если категория отсутствует, вернуть сообщение об этом
    if category is None:
        raise HTTPException(
            status_code=404,
            detail=f"Category with given id '{id}' not found",
        )

    # Проверить, есть ли в магазине продукты данной категории
    # if product_repository.is_product_exists_by_category(db, category):

    #     # Если такие продукты есть, выбрасываем исключение
    #     raise HTTPException(
    #         status_code=409,
    #         detail=f"There are products with given category f{category.name} in store",
    #     )

    # Иначе удалить категорию и вернуть сообщение об этом
    category_repository.delete_category(db, id)
    db.commit()
    return {"message": f"Category with given id '{id}' successfully deleted"}


def get_category_by_id(db: Session, id: int) -> GetCategory:
    # Проверить, отсутствует ли категория с таким id
    if not category_repository.is_category_exists(db=db, id=id):
        # Если категории нет, выбрасываем исключение
        raise HTTPException(
            status_code=404, detail=f"Category with given id'{id}' does not exist."
        )

    # Иначе вернуть категорию
    return category_repository.get_category_by_id(db, id)
