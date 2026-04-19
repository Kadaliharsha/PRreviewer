from pydantic import BaseModel, Field
from typing import Literal


class VerificationResult(BaseModel):
    mismatch_score: Literal["LOW", "MEDIUM", "HIGH"]
    explanation: str = Field(min_length=10)
    claimed_summary: str = Field(min_length=5)
    actual_summary: str = Field(min_length=5)


class TrustRecord(BaseModel):
    username: str
    total_prs: int = 0
    mismatch_count: int = 0
    trust_score: float = 100.0
    last_verdicts: list[str] = Field(default_factory=list)

    def mismatch_rate(self) -> float:
        if self.total_prs == 0:
            return 0.0
        return self.mismatch_count / self.total_prs
