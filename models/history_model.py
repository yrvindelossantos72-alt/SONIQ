
from datetime import datetime
from models import db

class HistoryModel(db.Model):
    __tablename__ = "listening_history"

    history_id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=True
    )

    song_id = db.Column(
        db.Integer,
        db.ForeignKey("songs.song_id", ondelete="SET NULL"),
        nullable=True
    )

    song_title = db.Column(
        db.String(150),
        nullable=False
    )

    song_artist = db.Column(
        db.String(150),
        nullable=False
    )

    played_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )
