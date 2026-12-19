from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.products.models import Category, Product
from app.modules.products.schemas import CategoryCreate, ProductCreate, ProductUpdate


class ProductConflictError(Exception):
    pass


class ProductNotFoundError(Exception):
    pass


def create_category(db: Session, payload: CategoryCreate) -> Category:
    category = Category(name=payload.name.strip(), description=payload.description)
    db.add(category)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ProductConflictError("A category with this name already exists.") from exc
    db.refresh(category)
    return category


def list_categories(db: Session) -> list[Category]:
    return list(db.scalars(select(Category).where(Category.is_active.is_(True)).order_by(Category.name)))


def create_product(db: Session, payload: ProductCreate) -> Product:
    if payload.category_id is not None:
        category = db.get(Category, payload.category_id)
        if category is None or not category.is_active:
            raise ProductNotFoundError("The selected category does not exist or is inactive.")

    product = Product(
        sku=payload.sku.strip().upper(),
        name=payload.name.strip(),
        description=payload.description,
        category_id=payload.category_id,
        unit_of_measure=payload.unit_of_measure.strip(),
        minimum_stock=payload.minimum_stock,
    )
    db.add(product)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ProductConflictError("A product with this SKU already exists.") from exc
    db.refresh(product)
    return product


def list_products(
    db: Session, *, search: str | None, active_only: bool, limit: int, offset: int
) -> tuple[list[Product], int]:
    statement = select(Product)
    count_statement = select(func.count()).select_from(Product)

    if active_only:
        statement = statement.where(Product.is_active.is_(True))
        count_statement = count_statement.where(Product.is_active.is_(True))

    if search:
        term = f"%{search.strip()}%"
        condition = or_(Product.name.ilike(term), Product.sku.ilike(term))
        statement = statement.where(condition)
        count_statement = count_statement.where(condition)

    total = db.scalar(count_statement) or 0
    items = list(
        db.scalars(statement.order_by(Product.name).limit(limit).offset(offset))
    )
    return items, total


def get_product(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise ProductNotFoundError("Product not found.")
    return product


def update_product(db: Session, product_id: int, payload: ProductUpdate) -> Product:
    product = get_product(db, product_id)
    changes = payload.model_dump(exclude_unset=True)

    if "category_id" in changes and changes["category_id"] is not None:
        category = db.get(Category, changes["category_id"])
        if category is None or not category.is_active:
            raise ProductNotFoundError("The selected category does not exist or is inactive.")

    if "sku" in changes and changes["sku"] is not None:
        changes["sku"] = changes["sku"].strip().upper()
    if "name" in changes and changes["name"] is not None:
        changes["name"] = changes["name"].strip()
    if "unit_of_measure" in changes and changes["unit_of_measure"] is not None:
        changes["unit_of_measure"] = changes["unit_of_measure"].strip()

    for field, value in changes.items():
        setattr(product, field, value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ProductConflictError("A product with this SKU already exists.") from exc
    db.refresh(product)
    return product


def deactivate_product(db: Session, product_id: int) -> Product:
    product = get_product(db, product_id)
    product.is_active = False
    db.commit()
    db.refresh(product)
    return product
