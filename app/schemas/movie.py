from pydantic import BaseModel, Field
from typing import Optional, Annotated

class MovieIN(BaseModel):
    title:str =Field(1, max_length = 255)
    description: Optional[str] =Field(1, max_length = 100)
    genre: Optional[str]  =Field(1, max_length = 50)
    language : Optional[str] =Field(1, max_length = 100)
    director: Optional[str] 
    

class MovieOUT(BaseModel):
    title:str
    description: str
    genre: str
    language : str
    director: str
