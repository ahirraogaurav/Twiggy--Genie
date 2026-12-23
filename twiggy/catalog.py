import json
from pathlib import Path
from pydantic import ValidationError

from .models import Restaurant, Dish
#locate the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR =BASE_DIR / "data" / "twiggy_genie_v1"

#custom catalogue Exception

class CatalogError(ValueError):
    pass

def load_records(file_path:Path) -> list[dict]:
    """Read and validate a JSON dataset file."""

    try:
        with file_path.open("r",encoding="utf-8") as file:
            records = json.load(file)

    except FileNotFoundError as error:
        raise CatalogError(
            f"Dataset file not found : {file_path.name}"
        )from error
    except(OSError,UnicodeError)as error:
        raise CatalogError(
            f"Unable to read {file_path.name}"
        ) from error
    except json.JSONDecodeError as error:
        raise CatalogError(
            f"Invalid JSON :{file_path.name}"
        )from error
    if not isinstance(records,list):
        raise CatalogError("Dataset must contain list")
    if not records:
        raise CatalogError("Dataset is empty")
    if not all(isinstance(record,dict)for record in records):
        raise CatalogError("Empty record must be an object")
    return records
def index_records(records:list[dict]) -> dict[str,dict]:
    """Create a dictionary indexed by unique record IDs"""

    result={}
    for record in records:
        records_id=record.get("id")
        if not isinstance(records_id,str) or not records_id.strip():
            raise CatalogError("Missing or invalid record ID")
        if records_id in result:
            raise CatalogError(f"Duplicate ID :{records_id}")
        result[records_id]=record

    return result
def load_catalog(data_dir:Path=DATA_DIR):
    """laod restaurants and dishes with valid relationships"""

    restaurants= index_records(
        load_records(data_dir / "restaurants.json")
    )
    dishes = index_records(
        load_records(data_dir / "dishes.json")
    )
    for dish in dishes.values():

        restaurant_id=dish.get("restaurant_id")

        if(
            not isinstance(restaurant_id,str)
            or restaurant_id not in restaurants
        ):
            raise CatalogError(
            f"Invalid restaurant reference in {dish['id']}"
        )

    return restaurants ,dishes

def load_validated_catalog(data_dir: Path = DATA_DIR):

    restaurants, dishes = load_catalog(data_dir)

    try:

        validated_restaurants = {
            record_id: Restaurant.model_validate(record)
            for record_id, record in restaurants.items()
        }

        validated_dishes = {
            record_id: Dish.model_validate(record)
            for record_id, record in dishes.items()
        }

    except ValidationError as error:

        raise CatalogError(
            "Invalid catalogue field values"
        ) from error

    return validated_restaurants, validated_dishes
    