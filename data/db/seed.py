from sqlmodel import Session, select

from data.db.db_connection import engine
from enums.age_rating import AgeRating
from models.director import Director
from models.genre import Genre
from models.movie import Movie


INITIAL_GENRES = [
    "Ciencia Ficción",
    "Acción",
    "Drama",
    "Suspenso",
    "Animación",
    "Comedia",
    "Terror",
    "Aventura",
]

INITIAL_DIRECTORS = [
    {"name": "Christopher Nolan", "nationality": "Reino Unido", "is_active": True},
    {"name": "Quentin Tarantino", "nationality": "Estados Unidos", "is_active": True},
    {"name": "Denis Villeneuve", "nationality": "Canadá", "is_active": True},
    {"name": "Hayao Miyazaki", "nationality": "Japón", "is_active": True},
    {"name": "Bong Joon-ho", "nationality": "Corea del Sur", "is_active": True},
    {"name": "Greta Gerwig", "nationality": "Estados Unidos", "is_active": True},
    {"name": "Guillermo del Toro", "nationality": "México", "is_active": True},
    {"name": "Steven Spielberg", "nationality": "Estados Unidos", "is_active": True},
]

INITIAL_MOVIES = [
    {"title": "Inception", "director": "Christopher Nolan", "year": 2010, "watched": True, "genre": "Ciencia Ficción", "age_rating": AgeRating.PG_13},
    {"title": "Interstellar", "director": "Christopher Nolan", "year": 2014, "watched": True, "genre": "Ciencia Ficción", "age_rating": AgeRating.PG_13},
    {"title": "The Dark Knight", "director": "Christopher Nolan", "year": 2008, "watched": True, "genre": "Acción", "age_rating": AgeRating.PG_13},
    {"title": "Pulp Fiction", "director": "Quentin Tarantino", "year": 1994, "watched": True, "genre": "Drama", "age_rating": AgeRating.R},
    {"title": "Inglourious Basterds", "director": "Quentin Tarantino", "year": 2009, "watched": False, "genre": "Acción", "age_rating": AgeRating.R},
    {"title": "Dune", "director": "Denis Villeneuve", "year": 2021, "watched": True, "genre": "Ciencia Ficción", "age_rating": AgeRating.PG_13},
    {"title": "Blade Runner 2049", "director": "Denis Villeneuve", "year": 2017, "watched": False, "genre": "Ciencia Ficción", "age_rating": AgeRating.R},
    {"title": "El Viaje de Chihiro", "director": "Hayao Miyazaki", "year": 2001, "watched": True, "genre": "Animación", "age_rating": AgeRating.PG},
    {"title": "Parasite", "director": "Bong Joon-ho", "year": 2019, "watched": True, "genre": "Suspenso", "age_rating": AgeRating.R},
    {"title": "Barbie", "director": "Greta Gerwig", "year": 2023, "watched": False, "genre": "Comedia", "age_rating": AgeRating.PG_13},
    {"title": "El Laberinto del Fauno", "director": "Guillermo del Toro", "year": 2006, "watched": True, "genre": "Aventura", "age_rating": AgeRating.R},
    {"title": "Jurassic Park", "director": "Steven Spielberg", "year": 1993, "watched": True, "genre": "Aventura", "age_rating": AgeRating.PG_13},
]


def seed_database() -> None:
    with Session(engine) as session:
        existing_genres = session.exec(select(Genre)).all()
        if existing_genres:
            return

        genre_map: dict[str, int] = {}
        for name in INITIAL_GENRES:
            genre = Genre(name=name)
            session.add(genre)
            session.flush()
            if genre.id is not None:
                genre_map[name] = genre.id

        director_map: dict[str, int] = {}
        for item in INITIAL_DIRECTORS:
            director = Director(**item)
            session.add(director)
            session.flush()
            if director.id is not None:
                director_map[director.name] = director.id

        for item in INITIAL_MOVIES:
            movie = Movie(
                title=item["title"],
                director_id=director_map[item["director"]],
                year=item["year"],
                watched=item["watched"],
                genre_id=genre_map[item["genre"]],
                age_rating=item["age_rating"],
            )
            session.add(movie)

        session.commit()
