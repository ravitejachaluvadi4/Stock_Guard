import pytest
from pydantic import ValidationError
from app.modules.suppliers.schemas import SupplierCreate

def test_supplier_code_and_name_are_required():
    with pytest.raises(ValidationError):
        SupplierCreate(code="S1", name="x")

def test_supplier_email_must_be_valid():
    with pytest.raises(ValidationError):
        SupplierCreate(code="SUP-1", name="Supplier One", email="not-an-email")
