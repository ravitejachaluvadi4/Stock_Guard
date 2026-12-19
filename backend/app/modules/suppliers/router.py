from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.permissions import require_roles
from app.modules.suppliers import service
from app.modules.suppliers.schemas import SupplierCreate, SupplierResponse, SupplierUpdate
from app.modules.users.models import User, UserRole

router = APIRouter(prefix="/suppliers", tags=["Suppliers"])
MANAGERS = (UserRole.BUSINESS_ADMIN, UserRole.INVENTORY_MANAGER, UserRole.WAREHOUSE_MANAGER)

@router.get("", response_model=list[SupplierResponse])
def get_suppliers(include_inactive: bool = Query(default=False), db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return service.list_suppliers(db, include_inactive=include_inactive)

@router.post("", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
def add_supplier(payload: SupplierCreate, db: Session = Depends(get_db), _: User = Depends(require_roles(*MANAGERS))):
    try: return service.create_supplier(db, payload)
    except service.SupplierConflictError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc

@router.patch("/{supplier_id}", response_model=SupplierResponse)
def edit_supplier(supplier_id: int, payload: SupplierUpdate, db: Session = Depends(get_db), _: User = Depends(require_roles(*MANAGERS))):
    try: return service.update_supplier(db, supplier_id, payload)
    except service.SupplierNotFoundError as exc: raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.SupplierConflictError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc

@router.delete("/{supplier_id}", response_model=SupplierResponse)
def remove_supplier(supplier_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(*MANAGERS))):
    try: return service.deactivate_supplier(db, supplier_id)
    except service.SupplierNotFoundError as exc: raise HTTPException(status_code=404, detail=str(exc)) from exc
