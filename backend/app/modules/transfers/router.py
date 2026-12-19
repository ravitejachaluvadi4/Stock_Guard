from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.permissions import require_roles
from app.modules.transfers import service
from app.modules.transfers.schemas import TransferCreate, TransferItemResponse, TransferResponse
from app.modules.users.models import User, UserRole

router = APIRouter(prefix="/transfers", tags=["Stock transfers"])
MANAGERS = (UserRole.BUSINESS_ADMIN, UserRole.INVENTORY_MANAGER, UserRole.WAREHOUSE_MANAGER)


def serialize_transfer(transfer) -> TransferResponse:
    return TransferResponse(
        id=transfer.id, transfer_number=transfer.transfer_number,
        source_warehouse_id=transfer.source_warehouse_id,
        destination_warehouse_id=transfer.destination_warehouse_id,
        status=transfer.status, notes=transfer.notes, requested_by=transfer.requested_by,
        approved_by=transfer.approved_by, created_at=transfer.created_at,
        updated_at=transfer.updated_at,
        items=[TransferItemResponse(id=item.id, product_id=item.product_id, quantity=item.quantity) for item in transfer.items],
    )


@router.get("", response_model=list[TransferResponse])
def get_transfers(db: Session = Depends(get_db), _: User = Depends(require_roles(*MANAGERS, UserRole.WAREHOUSE_STAFF))):
    return [serialize_transfer(item) for item in service.list_transfers(db)]


@router.post("", response_model=TransferResponse, status_code=status.HTTP_201_CREATED)
def add_transfer(payload: TransferCreate, db: Session = Depends(get_db), user: User = Depends(require_roles(*MANAGERS))):
    try:
        return serialize_transfer(service.create_transfer(db, payload, user.id))
    except service.TransferNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.TransferConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{transfer_id}/approve", response_model=TransferResponse)
def approve(transfer_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(*MANAGERS))):
    try:
        return serialize_transfer(service.approve_transfer(db, transfer_id, user.id))
    except service.TransferNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.TransferConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{transfer_id}/dispatch", response_model=TransferResponse)
def dispatch(transfer_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(*MANAGERS))):
    try:
        return serialize_transfer(service.dispatch_transfer(db, transfer_id, user.id))
    except service.TransferNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.TransferConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{transfer_id}/receive", response_model=TransferResponse)
def receive(transfer_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(*MANAGERS, UserRole.WAREHOUSE_STAFF))):
    try:
        return serialize_transfer(service.receive_transfer(db, transfer_id, user.id))
    except service.TransferNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.TransferConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/{transfer_id}/cancel", response_model=TransferResponse)
def cancel(transfer_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(*MANAGERS))):
    try:
        return serialize_transfer(service.cancel_transfer(db, transfer_id))
    except service.TransferNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.TransferConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
