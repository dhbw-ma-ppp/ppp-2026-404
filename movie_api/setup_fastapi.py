from fastapi import FastAPI, status

app = FastAPI(title="Movie recommendations")


# all information
@app.get("/movie/information/all", status_code=status.HTTP_200_OK)
def get_movie_information_card():
    """returns all movies with all information about it;
    if empty, returns empty list"""
    return {"message": "Hello World"}


@app.get("/movie/information/{id}", status_code=status.HTTP_200_OK)
def certain_movie_information(id):
    """returns movie name that matches the id,
    if it doesn't exist returns 404"""
    return {"message": "Hello World"}


# movie linked with id
@app.get("/movie/{title}", status_code=status.HTTP_200_OK)
def get_movie_id(title):
    """return movie id that's connected to movie name,
    if it doesn't exist returns 404"""
    return {"message": "Hello World"}


@app.get("/movie/genres/{id}", status_code=status.HTTP_200_OK)
def get_movie_name(id):
    """returns genre of certain movie"""
    return {"message": "Hello World"}


# filtered by genre
@app.get("/movie/{genres}/all", status_code=status.HTTP_200_OK)
def movies_by_genre(genres):
    """returns all movies with a certain genre"""
    return {"message": "Hello World"}


@app.get("/movie/genres/{id}", status_code=status.HTTP_200_OK)
def certain_movie_genres(id):
    """ "returns genre of a certain movie"""
    return {"message": "Hello World"}


# filtered by ratings
@app.get("/movie/{ratings}/all", status_code=status.HTTP_200_OK)
def movies_by_ratings(ratings):
    """returns all movies with a certain rating"""
    return {"message": "Hello World"}


@app.get("/movie/rating/{id}", status_code=status.HTTP_200_OK)
def certain_movie_rating(id):
    """returns rating of certain movie"""
    return {"message": "Hello World"}


# sort by moviefield
@app.get("/movie/moviefield/{id}", status_code=status.HTTP_200_OK)
def certain_movie_moviefield(id):
    """returns movie field of certain movie"""
    return {"message": "Hello World"}


@app.get("/movie/{moviefield}/all", status_code=status.HTTP_200_OK)
def movies_by_moviefield(moviefield):
    """returns all movies with a certain movie field"""
    return {"message": "Hello World"}


@app.get("/movie/random", status_code=status.HTTP_200_OK)
def get_random_movies():
    """returns random movie recommendations"""
    return {"message": "Hello World"}


@app.get("/movie/search/{query}", status_code=status.HTTP_200_OK)
def get_movie_search_result(query):
    """user enters part of movie name, returns result with query included in movie names"""
    return {"message": "Hello World"}


@app.get("/movie/{title}/{rating}/{tags}", status_code=status.HTTP_200_OK)
def safe_new_movie(title, rating, tags):
    """user enters new movie,
    data of movie, including rating, is added to dataFrame"""
    return {"message": "Hello World"}
