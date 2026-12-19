from decimal import Decimal
from sqlalchemy import select

from app.db.session import SessionLocal
from app.modules.inventory.models import Inventory, MovementType, StockMovement
from app.modules.products.models import Category, Product
from app.modules.suppliers.models import Supplier
from app.modules.users.models import User, UserRole
from app.modules.warehouses.models import Warehouse


def main() -> None:
    with SessionLocal() as db:
        admin = db.scalar(select(User).where(User.role == UserRole.BUSINESS_ADMIN).order_by(User.id))
        if admin is None:
            raise SystemExit("Create a business administrator first: python -m scripts.create_admin")

        category = db.scalar(select(Category).where(Category.name == "Electronics"))
        if category is None:
            category = Category(name="Electronics", description="Demo electronic products")
            db.add(category)
            db.flush()

        warehouse = db.scalar(select(Warehouse).where(Warehouse.code == "BLR-CENTRAL"))
        if warehouse is None:
            warehouse = Warehouse(
                code="BLR-CENTRAL", name="Bengaluru Central",
                address_line="12 Industrial Layout", city="Bengaluru",
                state="Karnataka", postal_code="560001", is_active=True,
            )
            db.add(warehouse)
            db.flush()

        destination_warehouse = db.scalar(
            select(Warehouse).where(Warehouse.code == "BLR-NORTH")
        )
        if destination_warehouse is None:
            destination_warehouse = Warehouse(
                code="BLR-NORTH", name="Bengaluru North",
                address_line="48 Logistics Park", city="Bengaluru",
                state="Karnataka", postal_code="560045", is_active=True,
            )
            db.add(destination_warehouse)
            db.flush()

        supplier = db.scalar(select(Supplier).where(Supplier.code == "SUP-DEMO"))
        if supplier is None:
            db.add(Supplier(
                code="SUP-DEMO", name="Northstar Components",
                email="orders@example.com", phone="+91 80000 00000",
                address="Bengaluru, Karnataka", is_active=True,
            ))

        samples = [
            ("SKU-MOUSE-001", "Wireless Mouse", Decimal("10"), Decimal("4")),
            ("SKU-KEYBOARD-001", "Mechanical Keyboard", Decimal("5"), Decimal("18")),
            ("SKU-USBC-001", "USB-C Cable", Decimal("20"), Decimal("45")),
        ]
        created_balances = 0
        for sku, name, minimum_stock, opening_stock in samples:
            product = db.scalar(select(Product).where(Product.sku == sku))
            if product is None:
                product = Product(
                    sku=sku, name=name, category_id=category.id,
                    unit_of_measure="unit", minimum_stock=minimum_stock,
                    is_active=True,
                )
                db.add(product)
                db.flush()

            balance = db.scalar(select(Inventory).where(
                Inventory.product_id == product.id,
                Inventory.warehouse_id == warehouse.id,
            ))
            if balance is None:
                balance = Inventory(
                    product_id=product.id, warehouse_id=warehouse.id,
                    on_hand=opening_stock, reserved=Decimal("0"),
                )
                db.add(balance)
                db.flush()
                db.add(StockMovement(
                    inventory_id=balance.id, movement_type=MovementType.RECEIPT.value,
                    quantity=opening_stock, reference_type="demo_seed",
                    note="Opening demo balance", performed_by=admin.id,
                ))
                created_balances += 1

        db.commit()
        print(
            f"Demo data is ready in {warehouse.code} and {destination_warehouse.code}. "
            f"New opening balances: {created_balances}."
        )
        print("Sign in with your business administrator account and open the Overview and Inventory pages.")


if __name__ == "__main__":
    main()
