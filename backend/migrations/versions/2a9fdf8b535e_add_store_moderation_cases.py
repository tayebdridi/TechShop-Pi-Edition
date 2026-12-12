
from alembic import op
import sqlalchemy as sa


revision = "2a9fdf8b535e"
down_revision = "95759e2c09b6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "store_moderation_cases",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("store_id", sa.Integer(), sa.ForeignKey("stores.id"), nullable=False),
        sa.Column("seller_id", sa.Integer(), sa.ForeignKey("sellers.id"), nullable=False),
        sa.Column("reported_by_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("violation_type", sa.String(length=100), nullable=False),
        sa.Column("severity", sa.String(length=30), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("evidence", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("suspension_triggered", sa.Boolean(), nullable=False),
        sa.Column("seller_response", sa.Text(), nullable=True),
        sa.Column("resolution", sa.Text(), nullable=True),
        sa.Column("resolved_by_admin_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
    )

    op.create_index("ix_store_moderation_cases_id", "store_moderation_cases", ["id"])
    op.create_index("ix_store_moderation_cases_store_id", "store_moderation_cases", ["store_id"])
    op.create_index("ix_store_moderation_cases_seller_id", "store_moderation_cases", ["seller_id"])
    op.create_index("ix_store_moderation_cases_status", "store_moderation_cases", ["status"])


def downgrade() -> None:
    op.drop_index("ix_store_moderation_cases_status", table_name="store_moderation_cases")
    op.drop_index("ix_store_moderation_cases_seller_id", table_name="store_moderation_cases")
    op.drop_index("ix_store_moderation_cases_store_id", table_name="store_moderation_cases")
    op.drop_index("ix_store_moderation_cases_id", table_name="store_moderation_cases")
    op.drop_table("store_moderation_cases")
