from pydantic import BaseModel, Field, ConfigDict
from pydantic_core import core_schema
from typing import Optional, Any
from datetime import datetime
from bson import ObjectId


class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(
        cls, source_type: Any, handler
    ) -> core_schema.CoreSchema:
        return core_schema.no_info_plain_validator_function(cls.validate)

    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return v
        if isinstance(v, str) and ObjectId.is_valid(v):
            return ObjectId(v)
        raise ValueError("Invalid ObjectId")

    @classmethod
    def __get_pydantic_json_schema__(cls, schema, handler):
        # Protocolo de pydantic >= 2.5: el hook recibe (schema, handler).
        # El core schema de este tipo es una plain validator function, que no
        # tiene representación JSON propia, así que se devuelve directamente
        # el tipo string (el ObjectId se serializa como hexadecimal).
        return {"type": "string"}


class BaseDocument(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_encoders={ObjectId: str}
    )
    
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    fecha_creacion: datetime = Field(default_factory=datetime.utcnow)
    fecha_modificacion: datetime = Field(default_factory=datetime.utcnow)
        
    def model_dump(self, **kwargs):
        # Convert ObjectId to string when serializing
        data = super().model_dump(**kwargs)
        if "_id" in data and data["_id"]:
            data["_id"] = str(data["_id"])
        return data