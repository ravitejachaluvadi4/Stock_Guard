from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.permissions import require_roles
from app.modules.users.models import User, UserRole
from app.modules.warehouses import service
from app.modules.warehouses.schemas import (
    WarehouseCreate,
    WarehouseResponse,
    WarehouseUpdate,
)

router = APIRouter(prefix="/warehouses", tags=["Warehouses"])


@router.get("", response_model=list[WarehouseResponse])
def get_warehouses(
    include_inactive: bool = Query(default=False),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[WarehouseResponse]:
    return service.list_warehouses(db, include_inactive)


@router.post("", response_model=WarehouseResponse, status_code=status.HTTP_201_CREATED)
def add_warehouse(
    payload: WarehouseCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.BUSINESS_ADMIN)),
) -> WarehouseResponse:
    try:
        return service.create_warehouse(db, payload)
    except service.WarehouseConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.patch("/{warehouse_id}", response_model=WarehouseResponse)
def edit_warehouse(
    warehouse_id: int,
    payload: WarehouseUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.BUSINESS_ADMIN, UserRole.WAREHOUSE_MANAGER)),
) -> WarehouseResponse:
    try:
        return service.update_warehouse(db, warehouse_id, payload)
    except service.WarehouseNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.patch("/{warehouse_id}/status", response_model=WarehouseResponse)
def change_warehouse_status(
    warehouse_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.BUSINESS_ADMIN)),
) -> WarehouseResponse:
    try:
        return service.set_warehouse_active(db, warehouse_id, is_active)
    except service.WarehouseNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
