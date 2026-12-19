from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.modules.suppliers.models import Supplier
from app.modules.suppliers.schemas import SupplierCreate, SupplierUpdate

class SupplierNotFoundError(Exception): pass
class SupplierConflictError(Exception): pass

def list_suppliers(db: Session, *, include_inactive: bool = False) -> list[Supplier]:
    statement = select(Supplier).order_by(Supplier.name.asc())
    if not include_inactive:
        statement = statement.where(Supplier.is_active.is_(True))
    return list(db.scalars(statement))

def create_supplier(db: Session, payload: SupplierCreate) -> Supplier:
    supplier = Supplier(
        code=payload.code.strip().upper(), name=payload.name.strip(),
        email=str(payload.email) if payload.email else None,
        phone=payload.phone.strip() if payload.phone else None,
        address=payload.address.strip() if payload.address else None, is_active=True,
    )
    db.add(supplier)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise SupplierConflictError("A supplier with this code already exists.") from exc
    except Exception:
        db.rollback()
        raise
    db.refresh(supplier)
    return supplier

def update_supplier(db: Session, supplier_id: int, payload: SupplierUpdate) -> Supplier:
    supplier = db.get(Supplier, supplier_id)
    if supplier is None: raise SupplierNotFoundError("Supplier not found.")
    changes = payload.model_dump(exclude_unset=True)
    for field in ("code", "name", "phone", "address"):
        if field in changes and changes[field] is not None:
            changes[field] = changes[field].strip()
    if changes.get("code") is not None: changes["code"] = changes["code"].upper()
    if changes.get("email") is not None: changes["email"] = str(changes["email"])
    for field, value in changes.items(): setattr(supplier, field, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise SupplierConflictError("A supplier with this code already exists.") from exc
    except Exception:
        db.rollback()
        raise
    db.refresh(supplier)
    return supplier

def deactivate_supplier(db: Session, supplier_id: int) -> Supplier:
    supplier = db.get(Supplier, supplier_id)
    if supplier is None: raise SupplierNotFoundError("Supplier not found.")
    supplier.is_active = False
    db.commit()
    db.refresh(supplier)
    return supplier
