# 404: Movie Recommendations

## What it does

A small web app for finding movies and getting recommendations, based on the
MovieLens dataset:

- **Search** movies by title and see their average rating and number of ratings.
- **"People who liked this also liked"**: for a movie, show the movies that are rated most
  similarly by the same users.
- **Personal recommendations**: enter a username, rate a few movies (0.5 to 5 stars) and get
  movies you will probably like. Ratings are saved, so you can come back later with the same name.

The recommendations come from an SVD model (scikit-learn `TruncatedSVD`) trained on the
MovieLens ratings, see [backend/model/model.py](backend/model/model.py). Movies with fewer than
10 ratings are not in the model; for them (and for users who only rated such movies) the app
falls back to comparing genres and release year, and without any usable ratings it shows the best
rated movies.

The backend is a FastAPI app ([movie_api/setup_fastapi.py](movie_api/setup_fastapi.py)) that
also serves the frontend (plain HTML/CSS/JS in [frontend/](frontend/)).

| Endpoint | What it returns |
|---|---|
| `GET /movie/random?n=5` | `n` random movies with their average rating |
| `GET /movie/search/{query}` | all movies whose title contains `query` (case-insensitive) |
| `GET /movie/similar/{id}?n=10` | the `n` movies most similar to movie `id`; 404 if it doesn't exist |
| `POST /user/{username}/rating?movie_id=..&rating=..` | saves a rating; 404 for an unknown movie, 422 for an invalid rating or empty name |
| `GET /user/{username}/recommendations?n=10` | the `n` recommendations for this user |

## How to start it

You need [uv](https://docs.astral.sh/uv/). In the repository folder:

```
uv sync
uv run main.py
```

Then open <http://127.0.0.1:8000> in a browser (API docs: <http://127.0.0.1:8000/docs>).
Stop the server with `Ctrl+C`.

On the first start the dataset is downloaded automatically (about 1 MB, needs internet), see
[The data](#the-data). Training the model takes a few seconds on every start.

`uv run main.py --test` runs the API and data tests first and then starts the server.
To only run all tests (like the CI does):

```
uv run pytest
```

## The data

**Source:** [MovieLens "latest small" dataset](https://grouplens.org/datasets/movielens/latest/)
by GroupLens Research, University of Minnesota
(download: <https://files.grouplens.org/datasets/movielens/ml-latest-small.zip>).

**Licence:** the [MovieLens usage licence](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html)
allows use for research and education, but **not** redistribution and not commercial use
without permission, and publications must cite the dataset:

> F. Maxwell Harper and Joseph A. Konstan. 2015. The MovieLens Datasets: History and Context.
> ACM Transactions on Interactive Intelligent Systems (TiiS) 5, 4: 19:1–19:19.
> <https://doi.org/10.1145/2827872>

Because of the licence the files are **not in git**. They are downloaded into
`backend/data_analysis/data_files/` the first time they are needed (or manually with
`uv run python backend/data_analysis/download_data.py`). If the GroupLens server is not
reachable, the script uses a mirror at fast.ai.

**Size:** 100,836 ratings and 3,683 tags from 610 users on 9,742 movies
(`ratings.csv`, `movies.csv`, `tags.csv`, `links.csv`, about 3 MB unpacked).

Ratings entered in the app are saved separately in `data_files/user_ratings.csv` and
`data_files/users.csv` (never in the MovieLens files) and are included in the model the next
time the app starts.

### What the data reflects, and what it doesn't

**Who collected it, and why:** GroupLens, a research lab at the University of Minnesota, runs
the movie recommendation website [movielens.org](https://movielens.org) for research on
recommender systems. The dataset is a snapshot of ratings made there between March 1996 and
September 2018 (released September 2018). GroupLens chose 610 users at random from those who had
rated at least 20 movies.

**What it reflects:** what a few hundred MovieLens users thought of the movies they chose to
watch and rate, on a 0.5–5 star scale.

**What's missing / biased:**

- **Who rates:** only MovieLens users, a self-selected, mostly English-speaking, internet-savvy
  audience, many of them interested in film. There is no information about age, gender or
  country, so we can't tell whose taste the recommendations reflect, but it is not "everyone".
- **Small sample:** 610 users. Most movies have very few ratings: about half of all movies are
  rated only once or twice, and only about 2,300 movies have the 10 ratings our model needs.
  Popular (mostly US) movies are rated a lot, older, foreign and niche movies hardly at all.
- **Only people who rated:** people rate movies they chose to watch, and every user has at least
  20 ratings. Users who quit early and movies nobody on the site watched are not in the data.
- **Time:** nothing after September 2018. Newer movies can't be found or recommended.
- **Content:** the movie data is only title, year and genres (19 genres; 34 movies have
  "(no genres listed)", 13 titles have no year). No actors, directors, plot or language.

**What our app can NOT tell you:**

- Whether a movie is objectively good: an average rating from a few users says little. That's
  why the search shows the number of ratings next to the average.
- Recommendations for movies after 2018 or movies that are not in the dataset.
- Anything about *why* movies are similar: the SVD features are learned from rating patterns and
  have no names. Similar movies are "rated alike by the same users", not "same actors or story".
- Good recommendations from very few ratings: with only one or two ratings, or only ratings of
  rarely rated movies, the app falls back to genres or the best rated movies (see `based_on`).

**How good is the model?** We have not measured its accuracy yet (e.g. by hiding some ratings
and comparing the predictions with them, against a simple baseline such as "predict each movie's
average rating" or "recommend the most popular movies"). We only looked at results by hand: the
similar movies of *Toy Story* include *Aladdin*, *Toy Story 2* and *Finding Nemo*, but also
*Erin Brockovich* or *Kiss Kiss Bang Bang*, i.e. "rated alike by the same people" is not always
"the same kind of movie". So we can't say how much better the recommendations are than a
popularity list.

## Team

| Member | GitHub | Main work packages |
|---|---|---|
|Henri|DataTrashHenri|Project structure, tests|
|Philip|PhilPL21|Frontend html/css/js|
|Amelie|HuckleBerryFinn550|API backend using FastAPI|
|Maximilian|maxwotschke|Model training, Data analysis|

The work packages are on the Project board of this repository. How we work: see
[WORKFLOW.md](WORKFLOW.md).
