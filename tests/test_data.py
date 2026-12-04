import pandas as pd

from backend.data_analysis.import_data import load_movies, load_ratings, load_links, load_tags


def test_movies():
    movies = load_movies()
    toy_story = movies.set_index("movieId").loc[1]

    assert toy_story["title"] == "Toy Story"
    assert toy_story["year"] == 1995
    assert "Animation" in toy_story["genres"]
    assert isinstance(toy_story["genres"], list)


def test_ratings():
    ratings = load_ratings()

    assert not ratings.empty
    assert ratings["rating"].between(0.5, 5.0).all()
    assert pd.api.types.is_datetime64_any_dtype(ratings["timestamp"])


def test_links():
    links = load_links()
    toy_story = links.set_index("movieId").loc[1]

    assert toy_story["imdbId"] == "0114709"
    assert toy_story["tmdbId"] == 862


def test_tags():
    tags = load_tags()

    assert not tags.empty
    assert isinstance(tags.iloc[0]["tag"], str)
    assert pd.api.types.is_datetime64_any_dtype(tags["timestamp"])
