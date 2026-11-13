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


class DocumentQuestion(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    question: str = Field(min_length=1, max_length=500)


class DocumentAnswer(BaseModel):
    document_id: int
    document_title: str
    answer: str
    source_quote: str | None = None


class DocumentListItem(BaseModel):
    id: int
    title: str
