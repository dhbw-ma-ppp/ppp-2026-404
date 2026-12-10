import pytest
from starlette.testclient import TestClient

# from urllib.parse import quote
from movie_api.setup_fastapi import app, movies, get_movie_search_result

title = movies.iloc[0]["title"]

client = TestClient(app)


@pytest.mark.parametrize(
    "endpoint",
    [
        "/movie/random?n=5",
        "/movie/search/Toy",
    ],
)
def test_fast_api(endpoint):
    response = client.get(endpoint)
    assert response.status_code == 200


def test_search_empty_query_returns_all_movies():
    result = get_movie_search_result("")
    assert len(result) == len(movies)
    assert {m["movieId"] for m in result} == set(movies["movieId"])
