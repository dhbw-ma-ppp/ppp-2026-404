"""Recommendation model: similar movies, user ratings and recommendations."""

from backend.model.model import SvdRecommender, build_recommender
from backend.model.rate_recommender import (
    add_rating,
    build_recommender_with_user_ratings,
    find_user_id,
    get_user_ratings,
    recommend_for_user,
)

__all__ = [
    "SvdRecommender",
    "add_rating",
    "build_recommender",
    "build_recommender_with_user_ratings",
    "find_user_id",
    "get_user_ratings",
    "recommend_for_user",
]
