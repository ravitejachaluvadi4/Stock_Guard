from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.modules.auth.permissions import require_roles
from app.modules.purchase_orders import service
from app.modules.purchase_orders.schemas import PurchaseOrderCreate, PurchaseOrderItemResponse, PurchaseOrderResponse, ReceivePurchaseOrderRequest
from app.modules.users.models import User, UserRole

router = APIRouter(prefix="/purchase-orders", tags=["Purchase orders"])
MANAGERS = (UserRole.BUSINESS_ADMIN, UserRole.INVENTORY_MANAGER, UserRole.WAREHOUSE_MANAGER)

def serialize_order(order) -> PurchaseOrderResponse:
    return PurchaseOrderResponse(
        id=order.id, order_number=order.order_number, supplier_id=order.supplier_id,
        warehouse_id=order.warehouse_id, status=order.status, expected_date=order.expected_date,
        notes=order.notes, created_by=order.created_by, created_at=order.created_at,
        updated_at=order.updated_at,
        items=[PurchaseOrderItemResponse(id=i.id, product_id=i.product_id, ordered_quantity=i.ordered_quantity,
              received_quantity=i.received_quantity, unit_cost=i.unit_cost) for i in order.items],
    )

@router.get("", response_model=list[PurchaseOrderResponse])
def get_purchase_orders(db: Session = Depends(get_db), _: User = Depends(require_roles(*MANAGERS, UserRole.WAREHOUSE_STAFF))):
    return [serialize_order(order) for order in service.list_purchase_orders(db)]

@router.get("/{order_id}", response_model=PurchaseOrderResponse)
def get_purchase_order(order_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(*MANAGERS, UserRole.WAREHOUSE_STAFF))):
    try: return serialize_order(service.get_purchase_order(db, order_id))
    except service.PurchaseOrderNotFoundError as exc: raise HTTPException(status_code=404, detail=str(exc)) from exc

@router.post("", response_model=PurchaseOrderResponse, status_code=status.HTTP_201_CREATED)
def add_purchase_order(payload: PurchaseOrderCreate, db: Session = Depends(get_db), user: User = Depends(require_roles(*MANAGERS))):
    try: return serialize_order(service.create_purchase_order(db, payload, user.id))
    except service.PurchaseOrderNotFoundError as exc: raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.PurchaseOrderConflictError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc

@router.post("/{order_id}/submit", response_model=PurchaseOrderResponse)
def submit_purchase_order(order_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(*MANAGERS))):
    try: return serialize_order(service.submit_purchase_order(db, order_id))
    except service.PurchaseOrderNotFoundError as exc: raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.PurchaseOrderConflictError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc

@router.post("/{order_id}/receive", response_model=PurchaseOrderResponse)
def receive_purchase_order(order_id: int, payload: ReceivePurchaseOrderRequest, db: Session = Depends(get_db), user: User = Depends(require_roles(*MANAGERS, UserRole.WAREHOUSE_STAFF))):
    try: return serialize_order(service.receive_purchase_order(db, order_id, payload, user.id))
    except service.PurchaseOrderNotFoundError as exc: raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.PurchaseOrderConflictError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc

@router.post("/{order_id}/cancel", response_model=PurchaseOrderResponse)
def cancel_purchase_order(order_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(*MANAGERS))):
    try: return serialize_order(service.cancel_purchase_order(db, order_id))
    except service.PurchaseOrderNotFoundError as exc: raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.PurchaseOrderConflictError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc
