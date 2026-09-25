"""add organization ownership to producers and production cycles"""
from alembic import op
import sqlalchemy as sa

revision = "0005_tenant_producers_production"
down_revision = "0004_tenant_scope"
branch_labels = None
depends_on = None

def _add_tenant_column(table: str) -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {c["name"] for c in inspector.get_columns(table)}
    if "organization_id" in columns:
        return
    op.add_column(table, sa.Column("organization_id", sa.String(32), nullable=True))
    op.create_foreign_key(
        f"fk_{table}_organization_id", table, "organizations",
        ["organization_id"], ["id"], ondelete="CASCADE"
    )
    op.execute(sa.text(
        f"UPDATE {table} SET organization_id = 'ORG-LEGACY' "
        "WHERE organization_id IS NULL"
    ))
    op.alter_column(table, "organization_id", nullable=False)
    op.create_index(f"ix_{table}_organization_id", table, ["organization_id"])

def upgrade() -> None:
    _add_tenant_column("producers")
    _add_tenant_column("production_cycles")

def downgrade() -> None:
    for table in ("production_cycles", "producers"):
        op.drop_index(f"ix_{table}_organization_id", table_name=table)
        op.drop_constraint(f"fk_{table}_organization_id", table, type_="foreignkey")
        op.drop_column(table, "organization_id")
