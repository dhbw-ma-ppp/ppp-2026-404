import pandas as pd
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.staticfiles import StaticFiles

from backend.data_analysis.import_data import (
    load_links,
    load_movies,
    load_ratings,
    load_tags,
)

# from backend.model import (
#     SvdRecommender,
#     add_rating,
#     build_recommender_with_user_ratings,
#     get_user_ratings,
#     recommend_for_user,
# )


movies = load_movies()
ratings = load_ratings()
tags = load_tags()
links = load_links()

# recommender = build_recommender_with_user_ratings()


app = FastAPI(title="Movie recommendations")


# JSON conversion
def to_records(df: pd.DataFrame) -> list[dict]:
    """DataFrame -> json list (NaN --> None)."""
    return df.astype(object).where(pd.notna(df), None).to_dict(orient="records")


# movie as dict
def get_movie_row(id: int) -> dict:
    """returns movie as dict"""
    result = movies[movies["movieId"] == id]
    if result.empty:
        raise HTTPException(status_code=404, detail=f"Movie {id} not found")
    return to_records(result)[0]


# all movies
@app.get("/movie/information/all", status_code=status.HTTP_200_OK)
def get_movie_information_card():
    """returns all movies with all information; empty list if none"""
    return to_records(movies)


# id, title conversion
@app.get("/movie/information/{id}", status_code=status.HTTP_200_OK)
def certain_movie_information(id: int):
    """returns the movie that matches the id, 404 if it doesn't exist"""
    return get_movie_row(id)


@app.get("/movie/id/{title}", status_code=status.HTTP_200_OK)
def get_movie_id(title: str):
    """returns the movie id for a title (case-insensitive), 404 if not found"""
    result = movies[movies["title"].str.lower() == title.lower()]
    if result.empty:
        raise HTTPException(status_code=404, detail=f"Movie '{title}' not found")
    return {"title": result.iloc[0]["title"], "movieId": int(result.iloc[0]["movieId"])}


# genre
@app.get("/movie/genres/{id}", status_code=status.HTTP_200_OK)
def certain_movie_genres(id: int):
    """returns the genres of a certain movie"""
    movie = get_movie_row(id)
    return {"movieId": id, "genres": movie["genres"]}


@app.get("/movie/genre/{genre}/all", status_code=status.HTTP_200_OK)
def movies_by_genre(genre: str):
    """returns all movies with a certain genre"""
    mask = movies["genres"].apply(lambda genres: genre in genres)
    return to_records(movies[mask])


# ratings
@app.get("/movie/rating/{id}", status_code=status.HTTP_200_OK)
def certain_movie_rating(id: int):
    """returns average rating and number of ratings of a movie"""
    get_movie_row(id)  # 404 if movie doesn't exist
    r = ratings[ratings["movieId"] == id]["rating"]
    return {
        "movieId": id,
        "average_rating": round(float(r.mean()), 2) if not r.empty else None,
        "count": int(r.size),
    }


@app.get("/movie/rating/min/{min_rating}/all", status_code=status.HTTP_200_OK)
def movies_by_ratings(min_rating: float):
    """returns all movies whose average rating is >= min_rating"""
    avg = ratings.groupby("movieId")["rating"].mean()
    ids = avg[avg >= min_rating].index
    return to_records(movies[movies["movieId"].isin(ids)])


@app.get("/movie/field/{id}/{field}", status_code=status.HTTP_200_OK)
def certain_movie_moviefield(id: int, field: str):
    """returns movie field of a certain movie"""
    if field not in movies.columns:
        raise HTTPException(status_code=400, detail=f"Unknown field '{field}'")
    return {field: get_movie_row(id)[field]}


@app.get("/movie/by-field/{field}/{value}/all", status_code=status.HTTP_200_OK)
def movies_by_moviefield(field: str, value: str):
    """returns all movies whose field contains the value"""
    if field not in movies.columns:
        raise HTTPException(status_code=400, detail=f"Unknown field '{field}'")
    mask = movies[field].astype(str).str.contains(value, case=False, regex=False)
    return to_records(movies[mask])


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


# @app.get("/movie/recommendet", status_code=status.HTTP_200_OK)
# def get_random_movies():
#     """returns movie recommendations"""
#     selected = movies.sample(n=min(n, len(movies))).copy()
#     selected_ratings = ratings[ratings["movieId"].isin(selected["movieId"])]
#     averages = selected_ratings.groupby("movieId")["rating"].mean().round(2)
#     return to_records(selected.assign(average_rating=selected["movieId"].map(averages)))
#
#
# @app.get("/movie/recommendation/{id}", status_code=status.HTTP_200_OK)
# def people_who_like_also_liked(id):
#     """returns all movies that people also liked"""
#
#     return to_records(movies[mask])
#
#

# # ---------- Neuer Film ----------
# @app.post("/movie", status_code=status.HTTP_201_CREATED)
# def save_new_movie(movie: NewMovie):
#     """adds a new movie with rating and tags to the DataFrames"""
#     global movies, ratings, tags
#
#     new_id = int(movies["movieId"].max()) + 1
#     now = int(time.time())
#
#     movies = pd.concat(
#         [movies, pd.DataFrame([{
#             "movieId": new_id,
#             "title": movie.title,
#             "genres": "|".join(movie.genres) or "(no genres listed)",
#         }])],
#         ignore_index=True,
#     )
#     ratings = pd.concat(
#         [ratings, pd.DataFrame([{
#             "userId": 0, "movieId": new_id,
#             "rating": movie.rating, "timestamp": now,
#         }])],
#         ignore_index=True,
#     )
#     if movie.tags:
#         tags = pd.concat(
#             [tags, pd.DataFrame([
#                 {"userId": 0, "movieId": new_id, "tag": t, "timestamp": now}
#                 for t in movie.tags
#             ])],
#             ignore_index=True,
#         )
#     return {"movieId": new_id, "title": movie.title}


app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
