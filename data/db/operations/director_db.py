from typing import Optional
from sqlalchemy import func
from sqlmodel import Session, select

from data.db.db_connection import engine
from models.director import Director, DirectorBase, DirectorUpdate


def create_director_db(director: DirectorBase) -> Director:
    normalized = director.name.strip().lower()
    with Session(engine) as session:
        existing = session.exec(
            select(Director).where(func.lower(func.trim(Director.name)) == normalized)
        ).first()
        if existing:
            raise ValueError(f"Director '{director.name}' already exists")
        new_director = Director.model_validate(director)
        session.add(new_director)
        session.commit()
        session.refresh(new_director)
        return new_director


def show_all_directors_db() -> list[Director]:
    with Session(engine) as session:
        return list(session.exec(select(Director)).all())


def show_active_directors_db() -> list[Director]:
    with Session(engine) as session:
        return list(session.exec(select(Director).where(Director.is_active == True)).all())  # noqa: E712


def show_inactive_directors_db() -> list[Director]:
    with Session(engine) as session:
        return list(session.exec(select(Director).where(Director.is_active == False)).all())  # noqa: E712


def find_one_director_db(director_id: int) -> Optional[Director]:
    with Session(engine) as session:
        return session.get(Director, director_id)


def find_director_by_name_db(name: str) -> Optional[Director]:
    pattern = f"%{name.strip()}%"
    with Session(engine) as session:
        return session.exec(
            select(Director).where(Director.name.ilike(pattern))
        ).first()


def update_one_director_db(director_id: int, director_update: DirectorUpdate) -> Optional[Director]:
    with Session(engine) as session:
        director = session.get(Director, director_id)
        if not director:
            return None
        update_data = director_update.model_dump(exclude_unset=True)
        if "name" in update_data and update_data["name"] is not None:
            normalized = update_data["name"].strip().lower()
            duplicate = session.exec(
                select(Director).where(
                    Director.id != director_id,
                    func.lower(func.trim(Director.name)) == normalized,
                )
            ).first()
            if duplicate:
                raise ValueError(f"Director '{update_data['name']}' already exists")
        for key, value in update_data.items():
            if value is not None:
                setattr(director, key, value)
        session.add(director)
        session.commit()
        session.refresh(director)
        return director


def deactivate_director_db(director_id: int) -> Optional[Director]:
    with Session(engine) as session:
        director = session.get(Director, director_id)
        if not director:
            return None
        director.is_active = False
        session.add(director)
        session.commit()
        session.refresh(director)
        return director
