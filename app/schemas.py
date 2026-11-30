from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


class Source(BaseModel):
    title: str
    filename: str
    page: int
    section: str


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]
    policy_found: bool
