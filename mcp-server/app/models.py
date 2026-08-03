from pydantic import BaseModel, Field
from typing import List, Optional

class Card(BaseModel):
    """
    Standard representation of an ADCB card (debit or credit).
    """
    id: str
    title: str
    card_type: str = Field(..., alias="cardType")
    category: str
    benefits: List[str]
    image_url: Optional[str] = Field(None, alias="imageUrl")
    min_salary: float = Field(5000.0, alias="minSalary")
    annual_fee: str = Field("Free for Life", alias="annualFee")
    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "id": "credit-traveller",
                "title": "ADCB Traveller Credit Card",
                "cardType": "credit",
                "category": "travel",
                "benefits": ["0% foreign exchange fee", "Airport lounge access"]
            }
        }
