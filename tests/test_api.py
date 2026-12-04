import pytest
from starlette.testclient import TestClient
from movie_api.setup_fastapi import app

client = TestClient(app)


@pytest.mark.parametrize(
    "endpoint",
    [
        "/movie/information/all",
        "/movie/information/1",
        "/movie/Toy%20Story",
        "/movie/genres/1",
        "/movie/Comedy/all",
        "/movie/4/all",
        "/movie/rating/1",
        "/movie/moviefield/1",
        "/movie/Action/all",
        "/movie/random",
        "/movie/search/Toy",
        "/movie/Toy%20Story/5/Animation",
    ],
)
def test_fast_api(endpoint):
    response = client.get(endpoint)
    assert response.status_code == 200
