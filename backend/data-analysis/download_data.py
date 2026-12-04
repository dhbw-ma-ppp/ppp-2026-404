"""Download the MovieLens "small" dataset into the data_files folder.

The license does not allow redistributing the files, so they are not in git.
Run this once after cloning:

    uv run python backend/data-analysis/download_data.py
"""

import io
import zipfile
from pathlib import Path

import requests

URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
DATA_DIRECTORY = Path(__file__).parent / "data_files"
FILES = ["movies.csv", "ratings.csv", "links.csv", "tags.csv", "README.txt"]


def download_data(force: bool = False) -> None:
    """Download and unpack the dataset; skip it if all files are already there."""
    if not force and all((DATA_DIRECTORY / name).exists() for name in FILES):
        print(f"data already in {DATA_DIRECTORY}")
        return

    print(f"downloading {URL} ...")
    response = requests.get(URL, timeout=60)
    response.raise_for_status()

    DATA_DIRECTORY.mkdir(exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        # die heruntergeladene Zip direkt aus dem Arbeitsspeicher öffnen (BytesIO verhält sich wie eine Datei),
        # damit keine temporäre Datei nötig ist
        for name in FILES:
            data = archive.read(f"ml-latest-small/{name}")
            (DATA_DIRECTORY / name).write_bytes(data)

