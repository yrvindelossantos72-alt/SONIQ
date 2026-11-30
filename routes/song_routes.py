from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

import os
import uuid
import re

from models import db
from models.song_model import SongModel
from models.history_model import HistoryModel
from song import Song


song_bp = Blueprint("songs", __name__)

# SHARED SONIQ DATA
songs = None
music_player = None

MUSIC_FOLDER = None
IMAGE_FOLDER = None

ALLOWED_AUDIO = {"mp3"}
ALLOWED_IMAGES = {"jpg", "jpeg", "png", "webp"}

save_songs = None
save_queue = None
save_history = None
song_to_dict = None
delete_uploaded_file = None


def init_song_routes(
    song_list,
    player,
    music_folder,
    image_folder,
    save_songs_func,
    save_queue_func,
    save_history_func,
    song_to_dict_func,
    delete_file_func
):
    global songs, music_player
    global MUSIC_FOLDER, IMAGE_FOLDER
    global save_songs, save_queue, save_history
    global song_to_dict, delete_uploaded_file

    songs = song_list
    music_player = player

    MUSIC_FOLDER = music_folder
    IMAGE_FOLDER = image_folder

    save_songs = save_songs_func
    save_queue = save_queue_func
    save_history = save_history_func
    song_to_dict = song_to_dict_func
    delete_uploaded_file = delete_file_func

# UPLOAD NEW SONG
@song_bp.route("/api/upload", methods=["POST"])
def upload_song():

    title = request.form.get("title", "").strip()
    artist = request.form.get("artist", "").strip()

    audio_file = request.files.get("audio_file")
    cover_file = request.files.get("cover_file")

    if not title or not artist:
        return jsonify({
            "error": "Song title and artist are required."
        }), 400

    if not audio_file or not audio_file.filename:
        return jsonify({
            "error": "Please select an MP3 file."
        }), 400

    audio_name = secure_filename(audio_file.filename)
    audio_extension = os.path.splitext(audio_name)[1].lower().lstrip(".")

    if audio_extension not in ALLOWED_AUDIO:
        return jsonify({
            "error": "Only MP3 files are allowed."
        }), 400

    cover_extension = None

    if cover_file and cover_file.filename:

        cover_name = secure_filename(cover_file.filename)

        cover_extension = os.path.splitext(
            cover_name
        )[1].lower().lstrip(".")

        if cover_extension not in ALLOWED_IMAGES:
            return jsonify({
                "error": "Album cover must be JPG, JPEG, PNG, or WEBP."
            }), 400

    unique_id = uuid.uuid4().hex

    audio_filename = f"{unique_id}.{audio_extension}"
    cover_filename = None

    if cover_extension:
        cover_filename = f"{unique_id}.{cover_extension}"

    audio_path = os.path.join(MUSIC_FOLDER, audio_filename)

    try:
        audio_file.save(audio_path)

        if cover_filename:
            cover_path = os.path.join(IMAGE_FOLDER, cover_filename)
            cover_file.save(cover_path)

        database_max_id = (
            db.session.query(db.func.max(SongModel.song_id)).scalar()
            or 0
        )

        memory_max_id = max(
            (song.song_id for song in songs),
            default=0
        )

        new_song_id = max(database_max_id, memory_max_id) + 1
        new_song = Song(
            new_song_id,
            title,
            artist,
            audio_filename,
            cover_filename
        )

        updated_songs = songs + [new_song]
        save_songs(updated_songs)

        database_song = SongModel(
            song_id=new_song.song_id,
            title=new_song.title,
            artist=new_song.artist,
            filename=new_song.filename,
            cover_image=new_song.cover_image
)

        db.session.add(database_song)
        db.session.commit()

        songs.append(new_song)
        music_player.add_song(new_song)

    except OSError as error:

        delete_uploaded_file(
            audio_filename,
            MUSIC_FOLDER,
            ALLOWED_AUDIO
        )

        delete_uploaded_file(
            cover_filename,
            IMAGE_FOLDER,
            ALLOWED_IMAGES
        )

        return jsonify({
            "error": f"Could not save uploaded song: {error}"
        }), 500

    except Exception as error:

        db.session.rollback()

        # Restore the original JSON playlist
        save_songs(songs)

        # Remove uploaded files
        delete_uploaded_file(
            audio_filename,
            MUSIC_FOLDER,
            ALLOWED_AUDIO
        )

        delete_uploaded_file(
            cover_filename,
            IMAGE_FOLDER,
            ALLOWED_IMAGES
        )

        return jsonify({
            "error": f"Could not save song to database: {error}"
        }), 500

    return jsonify({
        "message": "Song uploaded successfully!",
        "song": song_to_dict(new_song)
    }), 201

# EDIT SONG INFORMATION
@song_bp.route("/api/songs/<int:song_id>", methods=["PUT"])
def edit_song(song_id):

    data = request.get_json(silent=True) or {}

    title = data.get("title", "")
    artist = data.get("artist", "")

    if not isinstance(title, str) or not isinstance(artist, str):
        return jsonify({
            "error": "Song title and artist must be text."
        }), 400

    title = title.strip()
    artist = artist.strip()

    if not title or not artist:
        return jsonify({
            "error": "Song title and artist are required."
        }), 400

    song = next(
        (song for song in songs if song.song_id == song_id),
        None
    )

    if song is None:
        return jsonify({
            "error": "Song not found."
        }), 404

    database_song = db.session.get(SongModel, song_id)

    if database_song is None:
        return jsonify({
            "error": "Song not found in database."
        }), 404

    old_title = song.title
    old_artist = song.artist

    song.title = title
    song.artist = artist

    try:
        database_song.title = title
        database_song.artist = artist

        db.session.commit()
        save_songs(songs)

    except Exception as error:

        db.session.rollback()

        song.title = old_title
        song.artist = old_artist

        return jsonify({
            "error": f"Could not update song information: {error}"
        }), 500

    return jsonify({
        "message": "Song information updated successfully!",
        "song": song_to_dict(song)
    }), 200


# REMOVE SONG FROM PLAYLIST
@song_bp.route("/api/songs/<int:song_id>", methods=["DELETE"])
def remove_song(song_id):

    song = next(
        (song for song in songs if song.song_id == song_id),
        None
    )

    if song is None:
        return jsonify({
            "error": "Song not found."
        }), 404

    # FIND SONG IN SQLITE
    database_song = db.session.get(
        SongModel,
        song_id
    )

    if database_song is None:
        return jsonify({
            "error": "Song not found in database."
        }), 404

    updated_songs = [
        item for item in songs
        if item.song_id != song_id
    ]

    try:
       
        # PRESERVE HISTORY BUT REMOVE SONG REFERENCE
        HistoryModel.query.filter_by(
            song_id=song_id
        ).update(
            {"song_id": None},
            synchronize_session=False
        )

        # DELETE SONG FROM SQLITE
        db.session.delete(database_song)

        # UPDATE JSON BACKUP
        save_songs(updated_songs)

        # SAVE DATABASE CHANGES
        db.session.commit()

    except Exception as error:

        db.session.rollback()

        # RESTORE JSON BACKUP IF POSSIBLE
        try:
            save_songs(songs)
        except OSError:
            pass

        return jsonify({
            "error": f"Could not delete song: {error}"
        }), 500

    # REMOVE FROM CUSTOM LINKED LIST
    music_player.playlist.remove_song(song_id)
    songs.remove(song)

    # REMOVE SONG FROM QUEUE
    queue = music_player.play_queue
    queued_songs = queue.get_queue()

    queue.front = None
    queue.rear = None
    queue.size = 0

    for queued_song in queued_songs:
        if queued_song.song_id != song_id:
            queue.enqueue(queued_song)

    save_queue()

    # CLEAR CURRENT SONG IF REMOVED
    if (
        music_player.current_song is not None
        and music_player.current_song.song_id == song_id
    ):
        music_player.current_song = None

    # DELETE UPLOADED AUDIO FILE
    delete_uploaded_file(
        song.filename,
        MUSIC_FOLDER,
        ALLOWED_AUDIO
    )

    # DELETE UPLOADED COVER IMAGE
    delete_uploaded_file(
        song.cover_image,
        IMAGE_FOLDER,
        ALLOWED_IMAGES
    )

    return jsonify({
        "message": f"{song.title} was removed successfully."
    }), 200

# PLAY SONG API
@song_bp.route("/api/play/<int:song_id>", methods=["POST"])
def play_song_api(song_id):

    song = next(
        (song for song in songs if song.song_id == song_id),
        None
    )

    if song is None:
        return jsonify({"error": "Song not found"}), 404

    music_player.play_song(song)

    # SAVE LISTENING HISTORY TO SQLITE
    try:
        history_record = HistoryModel(
            user_id=None,
            song_id=song.song_id,
            song_title=song.title,
            song_artist=song.artist
        )

        db.session.add(history_record)
        db.session.commit()

    except Exception as error:
        db.session.rollback()

        return jsonify({
            "error": f"Could not save listening history to database: {error}"
        }), 500

    # KEEP JSON HISTORY AS BACKUP
    try:
        save_history()

    except OSError as error:
        return jsonify({
            "error": f"History saved to database, but JSON backup failed: {error}"
        }), 500

    return jsonify({
        "message": "Song added to listening history",
        "song": song_to_dict(song)
    })

