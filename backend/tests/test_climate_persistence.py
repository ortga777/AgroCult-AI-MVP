from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.climate import ClimateDailyModel
from app.models.parcel import ParcelModel


def _create_test_parcel(db, parcel_id):
    parcel = ParcelModel(
        id=parcel_id,
        name="Parcela climate test",
        latitude=-8.8383,
        longitude=13.2344,
        area_hectares=1.0,
    )
    db.add(parcel)
    db.commit()
    return parcel


def _cleanup(db, parcel_id):
    db.query(ClimateDailyModel).filter(
        ClimateDailyModel.parcel_id == parcel_id
    ).delete()
    db.query(ParcelModel).filter(ParcelModel.id == parcel_id).delete()
    db.commit()


def test_climate_daily_persists_in_postgresql(db_session):
    parcel_id = "TEST-CLIMATE-001"
    try:
        _create_test_parcel(db_session, parcel_id)

        row = ClimateDailyModel(
            parcel_id=parcel_id,
            day=date(2026, 9, 22),
            temperature_min_c=20.1,
            temperature_mean_c=24.3,
            temperature_max_c=29.7,
            precipitation_mm=2.5,
            et0_mm=4.1,
            source="test",
        )
        db_session.add(row)
        db_session.commit()

        db_session.expire_all()
        persisted = (
            db_session.query(ClimateDailyModel)
            .filter(
                ClimateDailyModel.parcel_id == parcel_id,
                ClimateDailyModel.day == date(2026, 9, 22),
            )
            .one()
        )

        assert persisted.precipitation_mm == 2.5
        assert persisted.et0_mm == 4.1
        assert persisted.source == "test"
    finally:
        _cleanup(db_session, parcel_id)


def test_climate_daily_rejects_duplicate_parcel_day(db_session):
    parcel_id = "TEST-CLIMATE-002"
    day = date(2026, 9, 22)
    try:
        _create_test_parcel(db_session, parcel_id)

        db_session.add(
            ClimateDailyModel(
                parcel_id=parcel_id,
                day=day,
                precipitation_mm=1.0,
                source="test",
            )
        )
        db_session.commit()

        with pytest.raises(IntegrityError):
            with db_session.begin_nested():
                db_session.add(
                    ClimateDailyModel(
                        parcel_id=parcel_id,
                        day=day,
                        precipitation_mm=9.0,
                        source="duplicate-test",
                    )
                )
                db_session.flush()
    finally:
        _cleanup(db_session, parcel_id)
