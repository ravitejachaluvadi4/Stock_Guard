from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.permissions import require_roles
from app.modules.inventory import service
from app.modules.inventory.schemas import (
    InventoryAdjustmentCreate,
    InventoryListResponse,
    InventoryResponse,
    StockMovementResponse,
)
from app.modules.users.models import User, UserRole

router = APIRouter(prefix="/inventory", tags=["Inventory"])


def to_inventory_response(row) -> InventoryResponse:
    return InventoryResponse(
        id=row.id,
        product_id=row.product_id,
        warehouse_id=row.warehouse_id,
        on_hand=row.on_hand,
        reserved=row.reserved,
        available=row.on_hand - row.reserved,
        updated_at=row.updated_at,
    )


@router.get("", response_model=InventoryListResponse)
def get_inventory(
    warehouse_id: int | None = Query(default=None, gt=0),
    product_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(
        UserRole.BUSINESS_ADMIN,
        UserRole.INVENTORY_MANAGER,
        UserRole.WAREHOUSE_MANAGER,
        UserRole.WAREHOUSE_STAFF,
    )),
) -> InventoryListResponse:
    rows, total = service.list_inventory(
        db,
        warehouse_id=warehouse_id,
        product_id=product_id,
        limit=limit,
        offset=offset,
    )
    return InventoryListResponse(
        items=[to_inventory_response(row) for row in rows],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post("/adjustments", response_model=InventoryResponse, status_code=status.HTTP_200_OK)
def adjust_inventory(
    payload: InventoryAdjustmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(
        UserRole.BUSINESS_ADMIN, UserRole.INVENTORY_MANAGER
    )),
) -> InventoryResponse:
    try:
        row = service.adjust_stock(db, payload, current_user.id)
        return to_inventory_response(row)
    except service.InventoryNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.InsufficientStockError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except service.InvalidAdjustmentError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/movements", response_model=list[StockMovementResponse])
def get_stock_movements(
    inventory_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(
        UserRole.BUSINESS_ADMIN,
        UserRole.INVENTORY_MANAGER,
        UserRole.WAREHOUSE_MANAGER,
        UserRole.WAREHOUSE_STAFF,
    )),
) -> list[StockMovementResponse]:
    rows, _total = service.list_movements(
        db, inventory_id=inventory_id, limit=limit, offset=offset
    )
    return [StockMovementResponse.model_validate(row) for row in rows]
