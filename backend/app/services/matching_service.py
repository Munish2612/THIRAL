from app.models import Requirement, Service
from app.schemas.matching import MatchRecommendation


def recommend_services(requirement: Requirement, services: list[Service], limit: int = 20) -> list[MatchRecommendation]:
    required = {skill.casefold().strip() for skill in requirement.required_skills if skill.strip()}
    results: list[MatchRecommendation] = []
    for service in services:
        offered = {skill.casefold().strip() for skill in service.skills if skill.strip()}
        matched = sorted(required & offered)
        skill_score = (len(matched) / len(required) * 70) if required else 0
        industry_match = service.category.casefold() == requirement.industry.casefold()
        location_match = bool(requirement.location and service.location and requirement.location.casefold() == service.location.casefold())
        score = round(skill_score + (20 if industry_match else 0) + (10 if location_match else 0))
        results.append(MatchRecommendation(
            target_type="service",
            target_id=service.id,
            title=service.title,
            score=score,
            matched_skills=matched,
            location_match=location_match,
        ))
    return sorted(results, key=lambda item: item.score, reverse=True)[:limit]

