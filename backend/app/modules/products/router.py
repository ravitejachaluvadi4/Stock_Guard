from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.permissions import require_roles
from app.modules.products import service
from app.modules.products.schemas import (
    CategoryCreate,
    CategoryResponse,
    ProductCreate,
    ProductListResponse,
    ProductResponse,
    ProductUpdate,
)
from app.modules.users.models import User, UserRole

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/categories", response_model=list[CategoryResponse])
def get_categories(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[CategoryResponse]:
    return service.list_categories(db)


@router.post(
    "/categories",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.BUSINESS_ADMIN, UserRole.INVENTORY_MANAGER)),
) -> CategoryResponse:
    try:
        return service.create_category(db, payload)
    except service.ProductConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("", response_model=ProductListResponse)
def get_products(
    search: str | None = Query(default=None, max_length=100),
    active_only: bool = True,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ProductListResponse:
    items, total = service.list_products(
        db, search=search, active_only=active_only, limit=limit, offset=offset
    )
    return ProductListResponse(items=items, total=total, limit=limit, offset=offset)


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def add_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.BUSINESS_ADMIN, UserRole.INVENTORY_MANAGER)),
) -> ProductResponse:
    try:
        return service.create_product(db, payload)
    except service.ProductConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except service.ProductNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ProductResponse:
    try:
        return service.get_product(db, product_id)
    except service.ProductNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.patch("/{product_id}", response_model=ProductResponse)
def edit_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.BUSINESS_ADMIN, UserRole.INVENTORY_MANAGER)),
) -> ProductResponse:
    try:
        return service.update_product(db, product_id, payload)
    except service.ProductNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.ProductConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.delete("/{product_id}", response_model=ProductResponse)
def remove_product(
    product_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.BUSINESS_ADMIN, UserRole.INVENTORY_MANAGER)),
) -> ProductResponse:
    try:
        return service.deactivate_product(db, product_id)
    except service.ProductNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
