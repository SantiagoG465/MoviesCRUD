from pathlib import Path
from fastapi.templating import Jinja2Templates

from enums.age_rating import AgeRating

BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(directory=BASE_DIR / "templates")

templates.env.globals["app_name"] = "MoviesCRUD"
templates.env.globals.update({
    "AgeRating": AgeRating,
})
