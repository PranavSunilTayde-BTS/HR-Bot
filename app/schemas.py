from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


class Source(BaseModel):
    title: str
    filename: str
    page: int
    section: str


class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]
    policy_found: bool
    usage: TokenUsage = TokenUsage()
