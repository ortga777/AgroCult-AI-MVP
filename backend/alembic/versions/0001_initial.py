"""initial schema"""
from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # The PostGIS extension must exist before SQLAlchemy creates Geometry columns.
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    from app.models.parcel import Base
    import app.models  # noqa: F401
    Base.metadata.create_all(bind=op.get_bind())

def downgrade() -> None:
    from app.models.parcel import Base
    import app.models  # noqa: F401
    Base.metadata.drop_all(bind=op.get_bind())
