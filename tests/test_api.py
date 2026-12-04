import pytest
from starlette.testclient import TestClient
from movie_api.setup_fastapi import app
from urllib.parse import quote
from movie_api.setup_fastapi import app, movies
title = movies.iloc[0]["title"]

client = TestClient(app)


@pytest.mark.parametrize(
    "endpoint",
    [
        "/movie/information/all",
        "/movie/information/1",
        f"/movie/id/{quote(title, safe='')}",
        "/movie/genres/1",
        "/movie/genre/Comedy/all",
        "/movie/rating/1",
        "/movie/rating/min/4/all",
        "/movie/field/1/title",
        "/movie/by-field/genres/Action/all",
        "/movie/random?n=5",
        "/movie/search/Toy",
    ],
)
def test_fast_api(endpoint):
    response = client.get(endpoint)
    assert response.status_code == 200
