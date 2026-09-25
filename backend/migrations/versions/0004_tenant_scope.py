"""add organization ownership to tenant resources"""
from alembic import op
import sqlalchemy as sa

revision = "0004_tenant_scope"
down_revision = "0003_saas_identity"
branch_labels = None
depends_on = None

def upgrade() -> None:
    conn = op.get_bind()
    conn.execute(sa.text("INSERT INTO organizations (id, name, slug, created_at) SELECT 'ORG-LEGACY', 'Legacy Data', 'legacy-data', CURRENT_TIMESTAMP WHERE NOT EXISTS (SELECT 1 FROM organizations)"))
    op.add_column("parcels", sa.Column("organization_id", sa.String(32), nullable=True))
    op.create_foreign_key("fk_parcels_organization_id", "parcels", "organizations", ["organization_id"], ["id"], ondelete="CASCADE")
    op.execute(sa.text("UPDATE parcels SET organization_id = 'ORG-LEGACY' WHERE organization_id IS NULL"))
    op.alter_column("parcels", "organization_id", nullable=False)
    op.create_index("ix_parcels_organization_id", "parcels", ["organization_id"])
    op.add_column("alerts", sa.Column("organization_id", sa.String(32), nullable=True))
    op.create_foreign_key("fk_alerts_organization_id", "alerts", "organizations", ["organization_id"], ["id"], ondelete="CASCADE")
    op.execute(sa.text("UPDATE alerts SET organization_id = 'ORG-LEGACY' WHERE organization_id IS NULL"))
    op.alter_column("alerts", "organization_id", nullable=False)
    op.create_index("ix_alerts_organization_id", "alerts", ["organization_id"])

def downgrade() -> None:
    op.drop_index("ix_alerts_organization_id", table_name="alerts")
    op.drop_constraint("fk_alerts_organization_id", "alerts", type_="foreignkey")
    op.drop_column("alerts", "organization_id")
    op.drop_index("ix_parcels_organization_id", table_name="parcels")
    op.drop_constraint("fk_parcels_organization_id", "parcels", type_="foreignkey")
    op.drop_column("parcels", "organization_id")
