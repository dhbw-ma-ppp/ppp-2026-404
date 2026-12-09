from pathlib import Path
import pandas as pd

from backend.data_analysis.download_data import download_data

DATA_DIRECTORY = Path(__file__).parent / "data_files"


def import_dataframe(file_name: str, **kwargs) -> pd.DataFrame:
    """Read one CSV file from the data_files folder into a DataFrame."""
    path = DATA_DIRECTORY / file_name
    if path.suffix != ".csv":
        raise ValueError(f"not a csv file: {file_name}")
    while not path.exists():
        download_data()
    return pd.read_csv(path, **kwargs)


def load_movies() -> pd.DataFrame:
    """Movies with parsed genres and release year.

    Columns: movieId, title, year, genres (list of strings).
    The year is taken from the end of the title, e.g. "Toy Story (1995)",
    and removed from the title. Movies without a year get <NA>.
    """
    movies = import_dataframe("movies.csv", dtype={"movieId": "int64", "title": "string"})
    title = movies["title"].str.strip()
    movies["year"] = title.str.extract(r"\((\d{4})\)$", expand=False).astype("Int64")
    movies["title"] = title.str.replace(r"\s*\(\d{4}\)$", "", regex=True)
    # extract: extracts the year the movie was published as an int
    # raw string, \( = (, \) = ), ( and ) = group, \d = a digit, {4} = 4 times the one before so 4 digits, $ = end of text
    # expand = single row, not a dataframe
    # replace: replaces the year, brackets and whitespaces after the movie name with an empty string
    # \s = whitespace
    # regex = tells pandas that its a regular expression

    movies["genres"] = movies["genres"].apply(parse_genres)
    return movies[["movieId", "title", "year", "genres"]]


def parse_genres(genres: str) -> list[str]:
    """Split "Adventure|Animation|Children" into a list.
    Movies without genres ("(no genres listed)" or an empty cell) get an empty list [].
    """
    if pd.isna(genres) or genres.strip() in ("", "(no genres listed)"):
        return []
    return genres.split("|")


def load_ratings(file_name: str = "ratings.csv") -> pd.DataFrame:
    """Ratings (0.5 to 5.0 stars) with timestamp converted to datetime.

    file_name: another ratings file in the data_files folder with the same columns,
    e.g. "user_ratings.csv" for the ratings saved by the app.
    """
    ratings = import_dataframe(
        file_name,
        dtype={"userId": "int64", "movieId": "int64", "rating": "float64"},
    )
    ratings["timestamp"] = pd.to_datetime(ratings["timestamp"], unit="s")
    return ratings


def load_links() -> pd.DataFrame:
    """Links to IMDb and TMDB.

    imdbId stays a string so leading zeros are kept ("0114709").
    tmdbId has missing values, so it uses the nullable Int64 type instead of float.
    """
    return import_dataframe(
        "links.csv",
        dtype={"movieId": "int64", "imdbId": "string", "tmdbId": "Int64"},
    )


def load_tags() -> pd.DataFrame:
    """User tags with timestamp converted to datetime."""
    tags = import_dataframe(
        "tags.csv",
        dtype={"userId": "int64", "movieId": "int64", "tag": "string"},
    )
    tags["timestamp"] = pd.to_datetime(tags["timestamp"], unit="s")
    return tags
