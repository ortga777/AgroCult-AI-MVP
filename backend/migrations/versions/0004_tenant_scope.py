"""add organization ownership to tenant resources"""
from alembic import op
import sqlalchemy as sa

revision = "0004_tenant_scope"
down_revision = "0003_saas_identity"
branch_labels = None
depends_on = None

def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())

    if "organizations" not in tables:
        raise RuntimeError("organizations table must exist before tenant scope migration")

    orgs = bind.execute(sa.text("SELECT 1 FROM organizations WHERE id = 'ORG-LEGACY' LIMIT 1")).first()
    if not orgs:
        bind.execute(sa.text(
            "INSERT INTO organizations (id, name, slug, created_at) "
            "VALUES ('ORG-LEGACY', 'Legacy Data', 'legacy-data', CURRENT_TIMESTAMP)"
        ))

    parcel_columns = {c["name"] for c in inspector.get_columns("parcels")}
    if "organization_id" not in parcel_columns:
        op.add_column("parcels", sa.Column("organization_id", sa.String(32), nullable=True))
        op.create_foreign_key(
            "fk_parcels_organization_id", "parcels", "organizations",
            ["organization_id"], ["id"], ondelete="CASCADE"
        )
        op.execute(sa.text("UPDATE parcels SET organization_id = 'ORG-LEGACY' WHERE organization_id IS NULL"))
        op.alter_column("parcels", "organization_id", nullable=False)
        op.create_index("ix_parcels_organization_id", "parcels", ["organization_id"])

    alert_columns = {c["name"] for c in inspector.get_columns("alerts")}
    if "organization_id" not in alert_columns:
        op.add_column("alerts", sa.Column("organization_id", sa.String(32), nullable=True))
        op.create_foreign_key(
            "fk_alerts_organization_id", "alerts", "organizations",
            ["organization_id"], ["id"], ondelete="CASCADE"
        )
        op.execute(sa.text(
            "UPDATE alerts SET organization_id = COALESCE("
            "(SELECT organization_id FROM parcels WHERE parcels.id = alerts.parcel_id), 'ORG-LEGACY') "
            "WHERE alerts.organization_id IS NULL"
        ))
        op.alter_column("alerts", "organization_id", nullable=False)
        op.create_index("ix_alerts_organization_id", "alerts", ["organization_id"])

def downgrade() -> None:
    op.drop_index("ix_alerts_organization_id", table_name="alerts")
    op.drop_constraint("fk_alerts_organization_id", "alerts", type_="foreignkey")
    op.drop_column("alerts", "organization_id")
    op.drop_index("ix_parcels_organization_id", table_name="parcels")
    op.drop_constraint("fk_parcels_organization_id", "parcels", type_="foreignkey")
    op.drop_column("parcels", "organization_id")
