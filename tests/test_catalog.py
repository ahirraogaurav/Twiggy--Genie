import json

import pytest

from twiggy.catalog import (
    CatalogError,
    load_catalog,
    load_records,
    index_records
)


# Test 1: Successful dataset loading
def test_real_catalog():

    restaurants, dishes = load_catalog()

    assert len(restaurants) == 120
    assert len(dishes) == 3000


# Test 2: Missing file
def test_missing_file(tmp_path):

    file_path = tmp_path / "missing.json"

    with pytest.raises(
        CatalogError,
        match="Dataset file not found"
    ):
        load_records(file_path)


# Test 3: Empty dataset
def test_empty_dataset(tmp_path):

    file_path = tmp_path / "empty.json"

    file_path.write_text("[]", encoding="utf-8")

    with pytest.raises(
        CatalogError,
        match="Dataset is empty"
    ):
        load_records(file_path)


# Test 4: Malformed JSON
def test_invalid_json(tmp_path):

    file_path = tmp_path / "invalid.json"

    file_path.write_text("{invalid", encoding="utf-8")

    with pytest.raises(
        CatalogError,
        match="Invalid JSON"
    ):
        load_records(file_path)


# Test 5: Duplicate ID
def test_duplicate_id():

    records = [
        {"id": "R001"},
        {"id": "R001"}
    ]

    with pytest.raises(
        CatalogError,
        match="Duplicate ID"
    ):
        index_records(records)


# Test 6: Invalid restaurant relationship
def test_invalid_restaurant_reference(tmp_path):

    restaurants = [
        {"id": "R001"}
    ]

    dishes = [
        {
            "id": "D0001",
            "restaurant_id": "R999"
        }
    ]

    (tmp_path / "restaurants.json").write_text(
        json.dumps(restaurants),
        encoding="utf-8"
    )

    (tmp_path / "dishes.json").write_text(
        json.dumps(dishes),
        encoding="utf-8"
    )

    with pytest.raises(
        CatalogError,
        match="Invalid restaurant reference"
    ):
        load_catalog(tmp_path)