from models import db


class SongModel(db.Model):

    __tablename__ = "songs"

    song_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    artist = db.Column(db.String(150), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    cover_image = db.Column(db.String(255), nullable=True)

    def __repr__(self):
        return f"<Song {self.title} - {self.artist}>"