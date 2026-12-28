from pydantic import BaseModel


class MatchRecommendation(BaseModel):
    target_type: str
    target_id: int
    title: str
    score: int
    matched_skills: list[str]
    location_match: bool

