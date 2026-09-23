from app.schemas import ParcelCreate, ProducerCreate

def test_producer_schema_accepts_angola_location():
    producer = ProducerCreate(
        name="Produtor piloto",
        province="Luanda",
        municipality="Viana",
        producer_type="individual",
    )
    assert producer.province == "Luanda"
    assert producer.municipality == "Viana"

def test_parcel_schema_can_link_producer():
    parcel = ParcelCreate(
        name="Parcela piloto",
        latitude=-8.8383,
        longitude=13.2344,
        area_hectares=5,
        crop="maize",
        soil_type="sandy",
        water_source="well",
        producer_id="PR-TEST",
    )
    assert parcel.producer_id == "PR-TEST"
