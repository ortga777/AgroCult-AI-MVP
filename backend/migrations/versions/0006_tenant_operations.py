"""add tenant ownership to irrigation, market, sales, logistics and impact"""
from alembic import op
import sqlalchemy as sa

revision = "0006_tenant_operations"
down_revision = "0005_tenant_producers_production"
branch_labels = None
depends_on = None

TABLES = ("irrigation", "buyers", "market_demands", "market_offers", "sales", "logistics", "impact_snapshots")

def _add(table):
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "organization_id" in {c["name"] for c in inspector.get_columns(table)}:
        return
    op.add_column(table, sa.Column("organization_id", sa.String(32), nullable=True))
    op.create_foreign_key(f"fk_{table}_organization_id", table, "organizations", ["organization_id"], ["id"], ondelete="CASCADE")
    if table == "irrigation":
        op.execute(sa.text("UPDATE irrigation i SET organization_id=p.organization_id FROM parcels p WHERE p.id=i.parcel_id"))
    elif table == "market_demands":
        op.execute(sa.text("UPDATE market_demands d SET organization_id=b.organization_id FROM buyers b WHERE b.id=d.buyer_id"))
    elif table == "market_offers":
        op.execute(sa.text("UPDATE market_offers o SET organization_id=p.organization_id FROM production_cycles p WHERE p.id=o.production_id"))
        op.execute(sa.text("UPDATE market_offers o SET organization_id=d.organization_id FROM market_demands d WHERE d.id=o.demand_id AND o.organization_id IS NULL"))
    elif table == "sales":
        op.execute(sa.text("UPDATE sales s SET organization_id=o.organization_id FROM market_offers o WHERE o.id=s.offer_id"))
    elif table == "logistics":
        op.execute(sa.text("UPDATE logistics l SET organization_id=s.organization_id FROM sales s WHERE s.id=l.sale_id"))
    else:
        op.execute(sa.text("UPDATE impact_snapshots SET organization_id='ORG-LEGACY' WHERE organization_id IS NULL"))
    op.execute(sa.text(f"UPDATE {table} SET organization_id='ORG-LEGACY' WHERE organization_id IS NULL"))
    op.alter_column(table, "organization_id", nullable=False)
    op.create_index(f"ix_{table}_organization_id", table, ["organization_id"])

def upgrade():
    for table in TABLES:
        _add(table)

def downgrade():
    for table in reversed(TABLES):
        op.drop_index(f"ix_{table}_organization_id", table_name=table)
        op.drop_constraint(f"fk_{table}_organization_id", table, type_="foreignkey")
        op.drop_column(table, "organization_id")
