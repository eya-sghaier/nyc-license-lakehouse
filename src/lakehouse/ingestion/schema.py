"""Canonical source-to-Bronze schema for NYC License Applications."""

import pyarrow as pa


# Original source column -> normalized Bronze column.
SOURCE_TO_BRONZE = {
    "application_id": "application_id",
    "license_number": "license_number",
    "license_type": "license_type",
    "submission_date": "submission_date",
    "business_name": "business_name",
    "status": "status",
    "date_closed": "date_closed",
    "longitude": "longitude",
    "census_tract_2010_": "census_tract_2010",
    "census_block_2010_": "census_block_2010",
    "latitude": "latitude",
    "application_type": "application_type",
    "building_number": "building_number",
    "street": "street",
    "street_2": "street_2",
    "unit_type": "unit_type",
    "unit": "unit",
    "bbl": "bbl",
    "city": "city",
    "state": "state",
    "zip": "zip",
    "contact_phone": "contact_phone",
    "bin": "bin",
    "community_board": "community_board",
    "business_category": "business_category",
    "temp_op_letter_issued": "temp_op_letter_issued",
    "street3": "street_3",
    "business_unique_id": "business_unique_id",
    "nta": "nta",
    "temp_op_letter_expiration": "temp_op_letter_expiration",
    "council_district": "council_district",
    "address_type": "address_type",
    "intake_channel": "intake_channel",
    "borough": "borough",
    "dba_trade_name": "dba_trade_name",
}

DATE_COLUMNS = {
    "submission_date",
    "date_closed",
    "temp_op_letter_issued",
    "temp_op_letter_expiration",
}

FLOAT_COLUMNS = {
    "latitude",
    "longitude",
}

TECHNICAL_COLUMNS = {
    "_source_file": pa.string(),
    "_ingested_at": pa.timestamp("us", tz="UTC"),
    "_batch_id": pa.string(),
}


def _source_arrow_type(source_column: str) -> pa.DataType:
    """Return the Arrow type for a source column."""
    bronze_column = SOURCE_TO_BRONZE[source_column]

    if bronze_column in DATE_COLUMNS:
        return pa.date32()

    if bronze_column in FLOAT_COLUMNS:
        return pa.float64()

    return pa.string()


BRONZE_SCHEMA = pa.schema(
    [
        pa.field(
            SOURCE_TO_BRONZE[source_column],
            _source_arrow_type(source_column),
        )
        for source_column in SOURCE_TO_BRONZE
    ]
    + [
        pa.field(column, data_type)
        for column, data_type in TECHNICAL_COLUMNS.items()
    ]
)


EXPECTED_SOURCE_COLUMNS = tuple(SOURCE_TO_BRONZE.keys())
EXPECTED_BRONZE_COLUMNS = tuple(BRONZE_SCHEMA.names)
