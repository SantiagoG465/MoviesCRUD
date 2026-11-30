from typing import Optional
from sqlmodel import Session, select

from data.db.db_connection import engine
from models.director import Director
from models.genre import Genre
from models.movie import Movie, MovieBase, MovieUpdate


def create_movie_db(movie: MovieBase) -> Movie:
    with Session(engine) as session:
        genre = session.get(Genre, movie.genre_id)
        if not genre:
            raise ValueError(f"Genre with id {movie.genre_id} does not exist")
        director = session.get(Director, movie.director_id)
        if not director:
            raise ValueError(f"Director with id {movie.director_id} does not exist")
        if not director.is_active:
            raise ValueError(f"Director with id {movie.director_id} is inactive")

        new_movie = Movie.model_validate(movie)
        session.add(new_movie)
        session.commit()
        session.refresh(new_movie)
        return new_movie


def show_all_movies_db() -> list[Movie]:
    with Session(engine) as session:
        return list(session.exec(select(Movie)).all())


def find_one_movie_db(movie_id: int) -> Optional[Movie]:
    with Session(engine) as session:
        return session.get(Movie, movie_id)


def update_one_movie_db(movie_id: int, movie_update: MovieUpdate) -> Optional[Movie]:
    with Session(engine) as session:
        movie = session.get(Movie, movie_id)
        if not movie:
            return None
        update_data = movie_update.model_dump(exclude_unset=True)
        if "genre_id" in update_data and update_data["genre_id"] is not None:
            if not session.get(Genre, update_data["genre_id"]):
                raise ValueError(f"Genre with id {update_data['genre_id']} does not exist")
        if "director_id" in update_data and update_data["director_id"] is not None:
            director = session.get(Director, update_data["director_id"])
            if not director:
                raise ValueError(f"Director with id {update_data['director_id']} does not exist")
            if not director.is_active:
                raise ValueError(f"Director with id {update_data['director_id']} is inactive")
        for key, value in update_data.items():
            if value is not None:
                setattr(movie, key, value)
        session.add(movie)
        session.commit()
        session.refresh(movie)
        return movie


def delete_one_movie_db(movie_id: int) -> Optional[Movie]:
    with Session(engine) as session:
        movie = session.get(Movie, movie_id)
        if not movie:
            return None
        session.delete(movie)
        session.commit()
        return movie


def filter_movies_by_genre_db(genre_id: int) -> list[Movie]:
    with Session(engine) as session:
        return list(session.exec(select(Movie).where(Movie.genre_id == genre_id)).all())
