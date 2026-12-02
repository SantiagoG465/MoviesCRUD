from typing import Optional
from sqlalchemy import func
from sqlmodel import Session, select

from data.db.db_connection import engine
from models.genre import Genre, GenreBase, GenreUpdate
from models.movie import Movie


def create_genre_db(genre: GenreBase) -> Genre:
    normalized = genre.name.strip().lower()
    with Session(engine) as session:
        existing = session.exec(
            select(Genre).where(func.lower(func.trim(Genre.name)) == normalized)
        ).first()
        if existing:
            raise ValueError(f"Genre '{genre.name}' already exists")
        new_genre = Genre.model_validate(genre)
        session.add(new_genre)
        session.commit()
        session.refresh(new_genre)
        return new_genre


def show_all_genres_db() -> list[Genre]:
    with Session(engine) as session:
        return list(session.exec(select(Genre)).all())


def find_one_genre_db(genre_id: int) -> Optional[Genre]:
    with Session(engine) as session:
        return session.get(Genre, genre_id)


def update_one_genre_db(genre_id: int, genre_update: GenreUpdate) -> Optional[Genre]:
    with Session(engine) as session:
        genre = session.get(Genre, genre_id)
        if not genre:
            return None
        update_data = genre_update.model_dump(exclude_unset=True)
        if "name" in update_data and update_data["name"] is not None:
            normalized = update_data["name"].strip().lower()
            duplicate = session.exec(
                select(Genre).where(
                    Genre.id != genre_id,
                    func.lower(func.trim(Genre.name)) == normalized,
                )
            ).first()
            if duplicate:
                raise ValueError(f"Genre '{update_data['name']}' already exists")
            genre.name = update_data["name"]
        session.add(genre)
        session.commit()
        session.refresh(genre)
        return genre


def delete_one_genre_db(genre_id: int) -> Optional[Genre]:
    with Session(engine) as session:
        genre = session.get(Genre, genre_id)
        if not genre:
            return None
        associated_movie = session.exec(select(Movie).where(Movie.genre_id == genre_id)).first()
        if associated_movie:
            raise ValueError(f"Cannot delete genre {genre_id} because it has associated movies")
        session.delete(genre)
        session.commit()
        return genre
