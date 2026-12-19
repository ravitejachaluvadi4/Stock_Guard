"""Create stock transfer tables.

Revision ID: 0006_transfers
Revises: 0005_purchase_orders
Create Date: 2026-12-19
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0006_transfers"
down_revision: Union[str, None] = "0005_purchase_orders"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "stock_transfers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("transfer_number", sa.String(length=40), nullable=False),
        sa.Column("source_warehouse_id", sa.Integer(), nullable=False),
        sa.Column("destination_warehouse_id", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("notes", sa.String(length=255), nullable=True),
        sa.Column("requested_by", sa.Integer(), nullable=False),
        sa.Column("approved_by", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("source_warehouse_id <> destination_warehouse_id", name="ck_transfer_different_warehouses"),
        sa.ForeignKeyConstraint(["source_warehouse_id"], ["warehouses.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["destination_warehouse_id"], ["warehouses.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["requested_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["approved_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_stock_transfers_transfer_number"), "stock_transfers", ["transfer_number"], unique=True)
    op.create_index(op.f("ix_stock_transfers_source_warehouse_id"), "stock_transfers", ["source_warehouse_id"])
    op.create_index(op.f("ix_stock_transfers_destination_warehouse_id"), "stock_transfers", ["destination_warehouse_id"])

    op.create_table(
        "stock_transfer_items",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("transfer_id", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Numeric(14, 3), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_transfer_item_quantity_positive"),
        sa.ForeignKeyConstraint(["transfer_id"], ["stock_transfers.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("transfer_id", "product_id", name="uq_transfer_product"),
    )
    op.create_index(op.f("ix_stock_transfer_items_transfer_id"), "stock_transfer_items", ["transfer_id"])
    op.create_index(op.f("ix_stock_transfer_items_product_id"), "stock_transfer_items", ["product_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_stock_transfer_items_product_id"), table_name="stock_transfer_items")
    op.drop_index(op.f("ix_stock_transfer_items_transfer_id"), table_name="stock_transfer_items")
    op.drop_table("stock_transfer_items")
    op.drop_index(op.f("ix_stock_transfers_destination_warehouse_id"), table_name="stock_transfers")
    op.drop_index(op.f("ix_stock_transfers_source_warehouse_id"), table_name="stock_transfers")
    op.drop_index(op.f("ix_stock_transfers_transfer_number"), table_name="stock_transfers")
    op.drop_table("stock_transfers")
