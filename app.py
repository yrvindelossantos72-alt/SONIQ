import os
import re
import json

from flask import Flask, jsonify

from services.music_player import MusicPlayer
from services.storage_service import (
    init_storage_service,
    set_songs,
    save_songs,
    save_queue,
    save_history,
    load_songs,
    load_queue,
    load_history
)

from models import db, login_manager
from models.user_model import UserModel
from models.song_model import SongModel

from routes.auth_routes import auth_bp
from routes.song_routes import song_bp, init_song_routes
from routes.queue_routes import queue_bp, init_queue_routes
from routes.history_routes import history_bp, init_history_routes
from routes.main_routes import main_bp, init_main_routes

app = Flask(__name__)

app.register_blueprint(auth_bp)
app.register_blueprint(song_bp)
app.register_blueprint(queue_bp)
app.register_blueprint(history_bp)
app.register_blueprint(main_bp)

app.config["SECRET_KEY"] = os.environ.get(
    "SONIQ_SECRET_KEY",
    "soniq-local-development-key-change-before-deployment"
)

# DATABASE CONFIGURATION
os.makedirs(app.instance_path, exist_ok=True)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///soniq.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
login_manager.init_app(app)

# FLASK-LOGIN USER LOADER
@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(UserModel, int(user_id))
    except (ValueError, TypeError):
        return None


# HANDLE UNAUTHORIZED REQUESTS
@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({
        "error": "Please log in to access this feature."
    }), 401


# CREATE DATABASE TABLES
with app.app_context():
    db.create_all()

print("SONIQ database tables created successfully!")

# UPLOAD CONFIGURATION
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024

MUSIC_FOLDER = os.path.join(app.root_path, "static", "music")
IMAGE_FOLDER = os.path.join(app.root_path, "static", "images")

if os.environ.get("SONIQ_EMPTY_LIBRARY") == "1":
    SONGS_FILE = os.path.join(app.instance_path, "render_songs.json")

    if not os.path.exists(SONGS_FILE):
        with open(SONGS_FILE, "w", encoding="utf-8") as file:
            json.dump([], file)
else:
    SONGS_FILE = os.path.join(app.root_path, "songs.json")

HISTORY_FILE = os.path.join(app.root_path, "history.json")
QUEUE_FILE = os.path.join(app.root_path, "queue.json")

os.makedirs(MUSIC_FOLDER, exist_ok=True)
os.makedirs(IMAGE_FOLDER, exist_ok=True)

# CONVERT SONG OBJECT TO DICTIONARY
def song_to_dict(song):
    return {
        "id": song.song_id,
        "title": song.title,
        "artist": song.artist,
        "filename": song.filename,
        "cover_image": song.cover_image
    }

# MIGRATE AND SYNCHRONIZE SONGS
def migrate_songs():

    try:
        for song in songs:

            existing_song = db.session.get(
                SongModel,
                song.song_id
            )

            if existing_song is None:

                database_song = SongModel(
                    song_id=song.song_id,
                    title=song.title,
                    artist=song.artist,
                    filename=song.filename,
                    cover_image=song.cover_image
                )

                db.session.add(database_song)

            else:

                existing_song.title = song.title
                existing_song.artist = song.artist
                existing_song.filename = song.filename
                existing_song.cover_image = song.cover_image

        db.session.commit()

        print("Songs successfully synchronized with SQLite!")

    except Exception:
        db.session.rollback()
        raise

# INITIALIZE MUSIC PLAYER
music_player = MusicPlayer()

# INITIALIZE STORAGE SERVICE
init_storage_service(
    SONGS_FILE,
    QUEUE_FILE,
    HISTORY_FILE,
    music_player,
    song_to_dict
)

# LOAD SAVED PLAYLIST
songs = load_songs()

# SET SONG LIBRARY IN STORAGE SERVICE
set_songs(songs)

# MIGRATE EXISTING SONGS TO SQLITE
with app.app_context():
    migrate_songs()

for song in songs:
    music_player.add_song(song)

load_history()
load_queue()

# DISPLAY STARTUP INFORMATION
def display_startup_information():

    print("SONIQ Playlist:")
    music_player.playlist.display_songs()

    print("SONIQ Listening History:")
    music_player.history.display_history()

# DELETE UPLOADED FILES SAFELY
def delete_uploaded_file(filename, folder, allowed_extensions):

    if not filename:
        return

    pattern = r"^[0-9a-f]{32}\.(" + "|".join(allowed_extensions) + r")$"

    if not re.fullmatch(pattern, filename):
        return

    file_path = os.path.join(folder, filename)

    if os.path.isfile(file_path):
        os.remove(file_path)

# INITIALIZE SONG ROUTES
init_song_routes(
    songs,
    music_player,
    MUSIC_FOLDER,
    IMAGE_FOLDER,
    save_songs,
    save_queue,
    save_history,
    song_to_dict,
    delete_uploaded_file
)

# INITIALIZE QUEUE ROUTES
init_queue_routes(
    songs,
    music_player,
    save_queue,
    song_to_dict
)

# INITIALIZE HISTORY ROUTES
init_history_routes(
    music_player,
    save_history
)

# INITIALIZE MAIN ROUTES
init_main_routes(
    music_player,
    song_to_dict
)

display_startup_information()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )

