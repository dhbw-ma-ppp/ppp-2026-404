"""Ratings entered by users of the app, and recommendations based on them.

The ratings are saved in their own file (user_ratings.csv in the data_files folder),
never in the MovieLens ratings.csv: a new download would overwrite that file.

Users are identified by a username. The first time a name is used, it gets its own
user id (saved in users.csv), so different users never overwrite each other's ratings.
Names are compared without upper/lower case and surrounding spaces: "Max" == " max ".

How to use it:
    recommender = build_recommender_with_user_ratings()   # once, when the API starts
    add_rating(recommender, "max", movie_id=1, rating=5)
    recommend_for_user(recommender, "max")

Recommendations use SvdRecommender.recommend, so new ratings work right away without
training the model again. The saved ratings only become part of the model the next time
it is trained (build_recommender_with_user_ratings, e.g. when the API starts).
"""

import pandas as pd

from backend.data_analysis.import_data import DATA_DIRECTORY, load_movies, load_ratings
from backend.model.model import SvdRecommender

USER_RATINGS_FILE = DATA_DIRECTORY / "user_ratings.csv"
USERS_FILE = DATA_DIRECTORY / "users.csv"
COLUMNS = ["userId", "movieId", "rating", "timestamp"]
# ratings like in MovieLens: 0.5, 1.0, 1.5, ... 5.0
ALLOWED_RATINGS = [x / 2 for x in range(1, 11)]


def load_user_ratings() -> pd.DataFrame:
    """All saved app ratings, same columns as load_ratings(); empty if nothing is saved yet."""
    if not USER_RATINGS_FILE.exists():
        return pd.DataFrame(
            {
                "userId": pd.Series(dtype="int64"),
                "movieId": pd.Series(dtype="int64"),
                "rating": pd.Series(dtype="float64"),
                "timestamp": pd.Series(dtype="datetime64[s]"),
            }
        )
    user_ratings = pd.read_csv(
        USER_RATINGS_FILE,
        dtype={"userId": "int64", "movieId": "int64", "rating": "float64"},
    )
    user_ratings["timestamp"] = pd.to_datetime(user_ratings["timestamp"], unit="s")
    return user_ratings


def save_user_ratings(user_ratings: pd.DataFrame) -> None:
    """Write the app ratings to the file; timestamp as seconds since 1970 like in MovieLens."""
    to_save = user_ratings[COLUMNS].copy()
    to_save["timestamp"] = to_save["timestamp"].astype("datetime64[s]").astype("int64")
    USER_RATINGS_FILE.parent.mkdir(exist_ok=True)
    to_save.to_csv(USER_RATINGS_FILE, index=False)


def load_users() -> pd.DataFrame:
    """All app users with columns userId and username; empty if there are none yet."""
    if not USERS_FILE.exists():
        return pd.DataFrame(
            {"userId": pd.Series(dtype="int64"), "username": pd.Series(dtype="string")}
        )
    return pd.read_csv(USERS_FILE, dtype={"userId": "int64", "username": "string"})


def _clean_username(username: str) -> str:
    """Remove spaces around the name; an empty name is not allowed."""
    username = username.strip()
    if not username:
        raise ValueError("username must not be empty")
    return username


def find_user_id(username: str) -> int | None:
    """The user id of a username, or None if nobody used this name yet."""
    username = _clean_username(username)
    users = load_users()
    match = users[users["username"].str.lower() == username.lower()]
    if match.empty:
        return None
    return int(match["userId"].iloc[0])


def get_or_create_user_id(username: str) -> int:
    """The user id of a username; a new name gets a new id that no one else has."""
    user_id = find_user_id(username)
    if user_id is not None:
        return user_id

    # new id: higher than every id in MovieLens, in the app users and in the app ratings
    users = load_users()
    used = pd.concat([load_ratings()["userId"], users["userId"], load_user_ratings()["userId"]])
    user_id = int(used.max()) + 1

    new_user = pd.DataFrame({"userId": [user_id], "username": [_clean_username(username)]})
    USERS_FILE.parent.mkdir(exist_ok=True)
    pd.concat([users, new_user], ignore_index=True).to_csv(USERS_FILE, index=False)
    return user_id


def add_rating(recommender: SvdRecommender, username: str, movie_id: int, rating: float) -> None:
    """Save one rating of a user; if they already rated this movie, the old rating is replaced.

    A username that is used for the first time gets a new user id.
    """
    if movie_id not in recommender.movies.index:
        raise KeyError(f"movie {movie_id} does not exist")
    if rating not in ALLOWED_RATINGS:
        raise ValueError(f"rating must be one of {ALLOWED_RATINGS}, got {rating}")

    user_id = get_or_create_user_id(username)
    user_ratings = load_user_ratings()
    same = (user_ratings["userId"] == user_id) & (user_ratings["movieId"] == movie_id)
    user_ratings = user_ratings[~same]

    new_row = pd.DataFrame(
        {
            "userId": [user_id],
            "movieId": [movie_id],
            "rating": [float(rating)],
            # UTC like the MovieLens timestamps, without time zone info like load_ratings()
            "timestamp": [pd.Timestamp.now(tz="UTC").tz_localize(None).floor("s")],
        }
    )
    save_user_ratings(pd.concat([user_ratings, new_row], ignore_index=True))


def get_user_ratings(username: str) -> dict[int, float]:
    """The ratings of one user as {movieId: rating}; empty for an unknown username."""
    user_id = find_user_id(username)
    if user_id is None:
        return {}
    user_ratings = load_user_ratings()
    users = user_ratings[user_ratings["userId"] == user_id]
    return dict(zip(users["movieId"], users["rating"]))


def recommend_for_user(recommender: SvdRecommender, username: str, n: int = 10) -> pd.DataFrame:
    """Recommendations based on the saved ratings of one user."""
    user_ratings = get_user_ratings(username)
    if not user_ratings:
        raise ValueError(f"user {username!r} has not rated any movies yet")
    return recommender.recommend(user_ratings, n)


def build_recommender_with_user_ratings() -> SvdRecommender:
    """Train the model on the MovieLens ratings plus the saved app ratings."""
    ratings = pd.concat([load_ratings(), load_user_ratings()], ignore_index=True)
    return SvdRecommender().fit(ratings, load_movies())


# test output, remove later (runs on every import of this file and saves the rating)
# recommender = build_recommender_with_user_ratings()
# username = "test"
# add_rating(recommender, username, movie_id=1, rating=5)  # Toy Story, 5 stars
# print(
#     f"user: {username} | user id: {find_user_id(username)} | ratings: {get_user_ratings(username)}"
# )
# print(f"recommendations for {username}:")
# print(recommend_for_user(recommender, username).to_string())
