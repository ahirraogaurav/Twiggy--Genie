from typing import Literal

from pydantic import BaseModel, Field, field_validator
from pydantic import BaseModel, Field, field_validator, EmailStr
Diet = Literal[
    "veg",
    "nonveg",
    "jain",
    "eggetarian"
]

City =Literal[
    "Bengaluru",
    "Mumbai",
    "Delhi",
    "Hyderabad",
    "Pune",
    "Chennai"
]

Allergen =Literal[
    "gluten",
    "tree_nut",
    "peanut",
    "soy",
    "dairy",
    "egg",
    "shellfish"
]

class Restaurant(BaseModel):

    id:str
    name:str
    city:City
    cuisine:str

    lat:float=Field(ge=-90,le=90)
    lng:float=Field(ge=-180,le=180)

    open_hours:str
    is_open:bool

    price_band:int=Field(gt=0)

class Dish(BaseModel):
    id:str
    restaurant_id:str
    name:str
    veg_type:Literal["veg","nonveg","egg"]

    jain_friendly:bool

    spice_level:int=Field(ge=0,le=5)

    allergens:list[Allergen]
    price:int=Field(gt=0)
    prep_minutes:int=Field(gt=0)
    rating:float=Field(ge=0,le=5)

class Profile(BaseModel):

    diet:Diet = "veg"
    allergens:list[Allergen]=Field(
        default_factory=list
    )

    city:City="Pune"
    budget:int=Field(default=500,gt=0)

    address:str=""

    lat:float| None=Field(
        default=None,ge=-90,le=90
    )
    lng:float| None=Field(
            default=None,ge=-180,le=180
        )
    @field_validator("allergens",mode="before")
    @classmethod
    def normalize_allergens(cls,value):

        if not isinstance(value,list):
            raise ValueError("Allergens must be a list")

        aliases={
            "peanuts":"peanut",
            "tree_nuts":"tree_nut",
            "eggs" : "egg"
        }

        normalized=[]

        for allergen in value:

            if not isinstance(allergen,str):
                raise ValueError("Allergen must be a string")
            allergen=(
                allergen.strip()
                .lower()
                .replace(" ","_")
                .replace("-","_")

            )
            allergen = aliases.get(allergen,allergen)

            if allergen not in normalized:
                normalized.append(allergen)

        return normalized

class Signup(Profile):

    email: EmailStr

    password: str = Field(
        min_length=12,
        max_length=128
    )

    name: str = Field(
        default="Food explorer",
        min_length=1,
        max_length=100
    )


class Login(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128
    )