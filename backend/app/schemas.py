from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    title: str = Field(min_length=1, max_length=120)
    text: str = Field(min_length=1, max_length=12000)


class DocumentRead(DocumentCreate):
    id: int
