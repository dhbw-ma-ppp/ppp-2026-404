"""Simple movie recommender based on SVD (singular value decomposition).

steps:
1. Build a user x movie table with the ratings (missing ratings are empty).
2. Subtract each movies average rating, so the table only says "rated better or worse
   than usual", and fill the missing ratings with 0 (average).
3. TruncatedSVD compresses the table: every movie gets a short vector of N_COMPONENTS
   numbers (hidden "taste" features). Movies that are rated alike get similar vectors.
4. Similar movies = movies whose vectors point in the same direction (cosine similarity).
5. Recommendations for new ratings: put the ratings into the same compressed space,
   turn them back into a full row and pick the movies the user should like most
   compared to their average rating.

Only movies with at least MIN_RATINGS ratings are used: a movie with one 5-star
rating is not the best movie, and its vector would be pure chance.
For similar movies of a movie with fewer ratings, a fallback compares genres and year
instead. Recommendations for ratings of only such movies use the genres of the rated
movies, and without any usable ratings the best rated movies.
The column "based_on" in the result says which way was used.
"""

import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD

from backend.data_analysis.import_data import load_movies, load_ratings

MIN_RATINGS = 10
N_COMPONENTS = 20


class SvdRecommender:
    def __init__(self, n_components: int = N_COMPONENTS, min_ratings: int = MIN_RATINGS):
        self.n_components = n_components
        self.min_ratings = min_ratings

    def fit(self, ratings: pd.DataFrame, movies: pd.DataFrame) -> "SvdRecommender":
        """Learn the movie vectors from the ratings."""
        # movies with enough ratings
        counts = ratings["movieId"].value_counts()
        popular = counts[counts >= self.min_ratings].index
        ratings = ratings[ratings["movieId"].isin(popular)]

        # user x movie table
        user_movie_table = ratings.pivot_table(index="userId", columns="movieId", values="rating")

        # rating minus movie average rating, missing ratings become 0 (average)
        self.movie_means = user_movie_table.mean()

        # SVD splits the table (users x movies) into three parts: U (users x features),
        # S (how important each feature is) and V (features x movies). With all features,
        # U * S * V gives back the table exactly. "Truncated" keeps only the n_components
        # most important features and drops the rest. So every
        # movie is described by n_components numbers instead of one rating per user.
        # The features are not chosen by us, the SVD finds the patterns that explain
        # most of the ratings (e.g. something like "family movie" or "action").
        # random_state=42: the algorithm uses random numbers, this makes results repeatable.
        # one row per movie, one column per hidden feature (V weighted by S)

        centered = (user_movie_table - self.movie_means).fillna(0)
        self.svd = TruncatedSVD(n_components=self.n_components, random_state=42)
        self.svd.fit(centered)

        self.movie_vectors = pd.DataFrame(
            self.svd.components_.T * self.svd.singular_values_,
            index=user_movie_table.columns,
        )
        # all movies (also the ones with few ratings), needed for titles and the fallback
        self.movies = movies.set_index("movieId")[["title", "year", "genres"]]
        self.rating_counts = counts.reindex(self.movies.index, fill_value=0)
        return self

    def similar_movies(self, movie_id: int, n: int = 10) -> pd.DataFrame:
        """The n movies that are rated most like the given movie ("people who liked this...").

        Movies with fewer than min_ratings ratings are not in the rating model, for them
        the result is based on genres and year instead (see column "based_on").
        """
        if movie_id not in self.movies.index:
            raise KeyError(f"movie {movie_id} does not exist")
        if movie_id not in self.movie_vectors.index:
            return self._similar_by_genres(movie_id, n)

        # cosine similarity: length of every vector set to 1, then dot product
        lengths = np.linalg.norm(self.movie_vectors, axis=1)
        normalized = self.movie_vectors.div(lengths, axis=0)
        similarity = normalized @ normalized.loc[movie_id]

        similarity = similarity.drop(movie_id).sort_values(ascending=False).head(n)
        return self._with_titles(similarity, "similarity", based_on="ratings")

    def _similar_by_genres(self, movie_id: int, n: int) -> pd.DataFrame:
        """Fallback for movies with too few ratings: movies with the same genres and a close year.

        Only movies from the rating model are suggested, so the results are movies that
        enough people have rated, not other movies with one or two ratings.
        """
        genres = set(self.movies.at[movie_id, "genres"])
        year = self.movies.at[movie_id, "year"]
        candidates = self.movies.loc[self.movie_vectors.index]

        # Jaccard similarity: shared genres / all genres of both movies (1 = same genres)
        def jaccard_similarity(other_genres: list[str]) -> float:
            union = genres | set(other_genres)
            return len(genres & set(other_genres)) / len(union) if union else 0.0

        table = pd.DataFrame(
            {
                "similarity": candidates["genres"].apply(jaccard_similarity),
                # unknown year: put the movie at the end of equally similar movies
                "year_gap": (candidates["year"] - year).abs().astype("Float64").fillna(1000),
            }
        )
        table = table.sort_values(["similarity", "year_gap"], ascending=[False, True]).head(n)

        count = self.rating_counts[movie_id]
        info = (
            f"genres and year: this movie was only rated {count} times, "
            f"at least {self.min_ratings} are needed to compare how it is rated"
        )
        return self._with_titles(table["similarity"], "similarity", based_on=info)

    def recommend(self, user_ratings: dict[int, float], n: int = 10) -> pd.DataFrame:
        """Recommend n movies for ratings like {movieId: rating, ...}.

        If none of the rated movies has at least min_ratings ratings, the recommendations
        are based on the genres of the rated movies instead, and without any usable
        ratings on the best rated movies (see column "based_on").
        """
        known = {m: r for m, r in user_ratings.items() if m in self.movie_means.index}
        if not known:
            return self._recommend_by_genres(user_ratings, n)

        # the new user as one row of the centered table
        row = pd.Series(0.0, index=self.movie_means.index)
        for movie_id, rating in known.items():
            row[movie_id] = rating - self.movie_means[movie_id]
            # compress the row and turn it back into a full row: for every movie, how much
            # better (> 0) or worse (< 0) than average this user would probably like it
        compressed = self.svd.transform(row.to_numpy().reshape(1, -1))
        restored = pd.Series(self.svd.inverse_transform(compressed)[0], index=row.index)
        # sort by this personal part only: adding the movie averages back would just
        # recommend the highest rated movies to everyone, because the averages differ a lot
        # more between movies than the personal part does
        score = restored.drop(list(known)).sort_values(ascending=False).head(n)
        return self._with_titles(score, "score", based_on="ratings")

    def _recommend_by_genres(self, user_ratings: dict[int, float], n: int) -> pd.DataFrame:
        """Fallback if none of the rated movies is in the rating model: recommend movies
        with the genres the user liked; without any genre information the best rated movies.

        Only movies from the rating model are suggested (enough ratings), sorted by genre
        score first and by their average rating if the score is the same.
        """
        # genre profile: every genre of a rated movie gets (rating - 3), so genres of
        # movies rated above 3 stars count positive and genres below 3 stars negative
        genre_weights = {}
        for movie_id, rating in user_ratings.items():
            if movie_id not in self.movies.index:
                continue
            for genre in self.movies.at[movie_id, "genres"]:
                genre_weights[genre] = genre_weights.get(genre, 0) + (rating - 3)

        candidates = self.movies.loc[self.movie_vectors.index].drop(
            list(user_ratings), errors="ignore"
        )

        # no genre information (no ratings, movies without genres, all rated 3 stars):
        # the best rated movies
        if not any(genre_weights.values()):
            best = self.movie_means.loc[candidates.index].sort_values(ascending=False).head(n)
            return self._with_titles(best, "score", based_on="popular: no usable ratings yet")

        # score of a movie: average weight of its genres, so movies with many genres
        # are not preferred just because they have more genres
        def genre_score(genres: list[str]) -> float:
            if not genres:
                return 0.0
            return sum(genre_weights.get(genre, 0) for genre in genres) / len(genres)

        table = pd.DataFrame(
            {
                "score": candidates["genres"].apply(genre_score),
                "average_rating": self.movie_means.loc[candidates.index],
            }
        )
        table = table.sort_values(["score", "average_rating"], ascending=False).head(n)

        info = (
            f"genres: none of the rated movies was rated at least {self.min_ratings} times, "
            "so the genres of the rated movies are compared"
        )
        return self._with_titles(table["score"], "score", based_on=info)

    def _with_titles(self, scores: pd.Series, name: str, based_on: str) -> pd.DataFrame:
        """Turn a Series movieId -> score into a table with title, year, score and
        what the result is based on."""
        result = self.movies.loc[scores.index, ["title", "year"]].copy()
        result[name] = scores.round(4)
        result["ratings"] = self.rating_counts.loc[scores.index]
        result["based_on"] = based_on
        return result.reset_index()


def build_recommender() -> SvdRecommender:
    """Load the data and train the recommender (takes a few seconds)."""
    return SvdRecommender().fit(load_ratings(), load_movies())


recommender = build_recommender()
print(recommender.similar_movies(1).to_string())
