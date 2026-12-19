"""Add database guards for operational state and movement integrity.

Revision ID: 0007_operational_invariants
Revises: 0006_transfers
"""
from typing import Sequence, Union
from alembic import op

revision: str = "0007_operational_invariants"
down_revision: Union[str, None] = "0006_transfers"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint("ck_purchase_orders_status_valid", "purchase_orders",
        "status IN ('draft', 'submitted', 'partially_received', 'received', 'cancelled')")
    op.create_check_constraint("ck_stock_transfers_status_valid", "stock_transfers",
        "status IN ('requested', 'approved', 'dispatched', 'received', 'cancelled')")
    op.create_check_constraint("ck_stock_movements_quantity_positive", "stock_movements", "quantity > 0")
    op.create_check_constraint("ck_stock_movements_type_valid", "stock_movements",
        "movement_type IN ('receipt', 'issue', 'adjustment_in', 'adjustment_out', 'reservation', 'release', 'transfer_in', 'transfer_out')")


def downgrade() -> None:
    op.drop_constraint("ck_stock_movements_type_valid", "stock_movements", type_="check")
    op.drop_constraint("ck_stock_movements_quantity_positive", "stock_movements", type_="check")
    op.drop_constraint("ck_stock_transfers_status_valid", "stock_transfers", type_="check")
    op.drop_constraint("ck_purchase_orders_status_valid", "purchase_orders", type_="check")
