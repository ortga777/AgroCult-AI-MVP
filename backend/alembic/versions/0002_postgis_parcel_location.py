"""add parcel spatial location"""
from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geometry

revision = "0002_postgis_parcel_location"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {c["name"] for c in inspector.get_columns("parcels")}
    if "location" not in columns:
        op.add_column(
            "parcels",
            sa.Column(
                "location",
                Geometry(geometry_type="POINT", srid=4326),
                nullable=True,
            ),
        )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_parcels_location_gist "
        "ON parcels USING GIST (location)"
    )
    op.execute(
        "UPDATE parcels SET location = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326) "
        "WHERE location IS NULL"
    )

def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_parcels_location_gist")
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {c["name"] for c in inspector.get_columns("parcels")}
    if "location" in columns:
        op.drop_column("parcels", "location")
