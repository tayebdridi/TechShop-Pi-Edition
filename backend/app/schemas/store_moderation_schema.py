from pydantic import BaseModel, Field


class StoreModerationDecision(BaseModel):
    action: str = Field(
        pattern="^(dismiss|warn|suspend)$"
    )
    resolution: str = Field(
        min_length=5,
        max_length=1000
    )

class StoreModerationCreate(BaseModel):
    violation_type: str = Field(min_length=3, max_length=100)
    severity: str = Field(
        default="medium",
        pattern="^(low|medium|high|critical)$"
    )
    description: str = Field(min_length=10, max_length=2000)
    evidence: str | None = Field(default=None, max_length=2000)
