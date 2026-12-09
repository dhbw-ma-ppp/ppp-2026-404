import pandas as pd
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.staticfiles import StaticFiles

from backend.data_analysis.import_data import (
    load_movies,
    load_ratings,
)

from backend.model import (
    add_rating,
    build_recommender_with_user_ratings,
    get_user_ratings,
    recommend_for_user,
)

movies = load_movies()
ratings = load_ratings()

recommender = build_recommender_with_user_ratings()
app = FastAPI(title="Movie recommendations")


# JSON conversion
def to_records(df: pd.DataFrame) -> list[dict]:
    """DataFrame -> json list (NaN --> None)."""
    return df.astype(object).where(pd.notna(df), None).to_dict(orient="records")


@app.get("/movie/random", status_code=status.HTTP_200_OK)
def get_random_movies(n: int = Query(5, ge=1, le=50)):
    """returns n random movies"""
    selected = movies.sample(n=min(n, len(movies))).copy()
    selected_ratings = ratings[ratings["movieId"].isin(selected["movieId"])]
    averages = selected_ratings.groupby("movieId")["rating"].mean().round(2)
    return to_records(selected.assign(average_rating=selected["movieId"].map(averages)))


@app.get("/movie/search/{query}", status_code=status.HTTP_200_OK)
def get_movie_search_result(query: str):
    """returns all movies whose title contains the query"""
    mask = movies["title"].str.contains(query, case=False, regex=False)
    avg_ratings = (
        ratings.groupby("movieId")["rating"].agg(average_rating="mean", count="count").reset_index()
    )

    avg_ratings["average_rating"] = avg_ratings["average_rating"].round(2)
    result = movies[mask].merge(avg_ratings, on="movieId", how="left")
    result["count"] = result["count"].fillna(0).astype(int)

    return to_records(result)


@app.get("/movie/similar/{id}", status_code=status.HTTP_200_OK)
def people_who_like_also_liked(id: int, n: int = 10):
    """returns all movies that people also liked"""
    try:
        result = recommender.similar_movies(id, n)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Movie {id} not found")
    return to_records(result)


@app.post("/user/{username}/rating", status_code=status.HTTP_201_CREATED)
def rate_movie(username: str, movie_id: int, rating: float):
    """saves the rating, a new username gets its own user id,
    404 if the movie doesn't exist, 422 if the rating or username is invalid"""
    try:
        add_rating(recommender, username, movie_id, rating)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Movie {movie_id} not found")
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    return {"username": username, "ratings": get_user_ratings(username)}


@app.get("/user/{username}/recommendations", status_code=status.HTTP_200_OK)
def recommendations(username: str, n: int = 10):
    """returns the n movies the user will probably like most,
    404 if the user hasn't rated any movies yet"""
    try:
        result = recommend_for_user(recommender, username, n)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    return to_records(result)


app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
