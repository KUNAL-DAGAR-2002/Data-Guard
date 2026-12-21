import json
from pydantic import BaseModel, Field, field_validator, model_validator, computed_field
from typing import List, Dict, Optional, Any
import datetime

#Our Pydantic Model
class Model(BaseModel):
    order_id : int
    outlet : str 
    amount : float
    quantity : int 
    date : datetime.date

    #Checking if the Data is existing, or not, and if present if it is in correct format or not, we do try to convert once, but if dont happen, so we mark it
    @model_validator(mode="before")
    def check_format(cls, data: Any) -> Any:
        required_fields = ("order_id", "outlet","amount", "quantity", "date")
        for field in required_fields:
            if field not in data or data[field] == None:
                raise ValueError(f"{field.upper()} MISSING")
                
            
        if isinstance(data, dict):
            if type(data["order_id"]) is not int:
                try:
                    if int(data["order_id"]):
                        pass
                except:
                    raise ValueError("ORDER ID IS NOT INT")
    
            if type(data["outlet"]) is not str:
                raise ValueError("OUTLET IS NOT STR")
    
            if type(data["amount"]) is not float:
                try:
                    if float(data["amount"]):
                        pass
                except:
                    raise ValueError("AMOUNT IS NOT FLOAT")
    
            if type(data["quantity"]) is not int:
                try:
                    if int(data["quantity"]):
                        pass
                except:
                    raise ValueError("QUANTITY IS NOT INT")
    
            if type(data["date"]) is not datetime.date:
                parsed = None
                for parser in (
                    datetime.date.fromisoformat,
                    lambda x: datetime.datetime.strptime(x, "%d-%m-%Y")
                ):
                    try:
                        parsed = parser(str(data["date"]))
                        break

                    except ValueError:
                        continue

                if parsed is None:
                    raise ValueError("DATE IS NOT IN DATE FORMAT")
    
    
        return data


    #constraint for checking remove invalid records
    @field_validator("date")
    def validate_date(cls, v) -> datetime.date:
        today = datetime.date.today()
        if v > today:
            raise ValueError("DATE ERROR")

        return v

    @field_validator("outlet")
    def validate_outlet(cls, v) -> str:
        if v == None:
            raise ValueError("Outlet Not Provided")
        if len(v.strip()) == 0:
            raise ValueError("OUTLET ERROR")
        return v.strip()

    @field_validator("amount")
    def validate_amount(cls, v) -> float:
        if v == None:
            raise ValueError("Amount Not Provided")
        
        if (v < float(0)) or (v == None):
            raise ValueError("AMOUNT ERROR")

        return v

    @field_validator("quantity")
    def validate_quantity(cls, v) -> float:
        if v == None:
            raise ValueError("Quantity Not Provided")
        if (v <= 0) or (v == None):
            raise ValueError("QUANTITY ERROR")
    
        return v


