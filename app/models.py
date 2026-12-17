from pydantic import BaseModel, ConfigDict, Field

class Detyra(BaseModel):
    model_config = ConfigDict(str_strip_whitespace = True)
    titulli: str = Field(min_length=1, max_length=100)
    perfunduar: bool = False

class DetyraPerditesim(BaseModel):
    model_config = ConfigDict(str_strip_whitespace = True)
    titulli: str | None = Field(default=None, min_length=1, max_length=100)
    perfunduar: bool | None = None

class DetyraPergjigje(BaseModel):
    id: int
    titulli: str
    perfunduar: bool

class FshirjePergjigje(BaseModel):
    message: str
    id: int

class PerdoruesKrijim(BaseModel):
    emri_perdoruesit: str = Field(min_length=3, max_length=50)
    fjalekalimi: str = Field(min_length=8, max_length=128)

class PerdoruesPergjigje(BaseModel):
    id: int
    emri_perdoruesit: str

class PerdoruesHyrje(BaseModel):
    emri_perdoruesit: str = Field(min_length=3, max_length=50)
    fjalekalimi: str = Field(min_length=8, max_length=128)

class HyrjePergjigje(BaseModel):
    message: str
    emri_perdoruesit: str

class TokenPergjigje(BaseModel):
    access_token: str
    token_type: str