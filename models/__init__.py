from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()

# Import all database models
from models.song_model import SongModel
from models.user_model import UserModel
from models.history_model import HistoryModel