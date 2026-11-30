import os
import json

from song import Song

# STORAGE CONFIGURATION
SONGS_FILE = None
QUEUE_FILE = None
HISTORY_FILE = None
song_to_dict = None
music_player = None
songs = None


def init_storage_service(
    songs_file,
    queue_file,
    history_file,
    player,
    song_to_dict_func
):
    global SONGS_FILE, QUEUE_FILE, HISTORY_FILE
    global music_player, song_to_dict

    SONGS_FILE = songs_file
    QUEUE_FILE = queue_file
    HISTORY_FILE = history_file
    music_player = player
    song_to_dict = song_to_dict_func


def set_songs(song_list):
    global songs
    songs = song_list

# SAVE DATA TO JSON SAFELY
def save_json(filename, data):

    temporary_file = filename + ".tmp"

    try:
        with open(temporary_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        os.replace(temporary_file, filename)

    except OSError:
        if os.path.exists(temporary_file):
            os.remove(temporary_file)
        raise

# SAVE PLAYLIST
def save_songs(song_list):
    save_json(
        SONGS_FILE,
        [song_to_dict(song) for song in song_list]
    )

# DEFAULT SONGS
def create_default_songs():
    return [
        Song(1, "Perfect", "Ed Sheeran", "perfect.mp3"),
        Song(2, "Photograph", "Ed Sheeran", "photograph.mp3"),
        Song(3, "Happier", "Ed Sheeran", "happier.mp3")
    ]

# LOAD PLAYLIST
def load_songs():

    if not os.path.exists(SONGS_FILE):
        default_songs = create_default_songs()
        save_songs(default_songs)
        return default_songs

    try:
        with open(SONGS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("songs.json must contain a JSON list.")

        loaded_songs = []

        for item in data:
            loaded_songs.append(
                Song(
                    int(item["id"]),
                    item["title"],
                    item["artist"],
                    item["filename"],
                    item.get("cover_image")
                )
            )

        return loaded_songs

    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        raise RuntimeError(
            f"Could not load songs.json: {error}"
        ) from error

# SAVE PLAY QUEUE
def save_queue():

    queue_data = [
        song.song_id
        for song in music_player.play_queue.get_queue()
    ]

    save_json(QUEUE_FILE, queue_data)

# SAVE LISTENING HISTORY
def save_history():

    history_data = [
        song_to_dict(song)
        for song in music_player.history.get_history()
    ]

    save_json(HISTORY_FILE, history_data)

# LOAD LISTENING HISTORY
def load_history():

    if not os.path.exists(HISTORY_FILE):
        save_history()
        return

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history_data = json.load(file)

        if not isinstance(history_data, list):
            raise ValueError("history.json must contain a JSON list.")

        for item in history_data:

            song_id = int(item["id"])

            # Reuse playlist song object when available
            song = next(
                (s for s in songs if s.song_id == song_id),
                None
            )

            # Keep historical records even if a song
            # is no longer in the current playlist
            if song is None:
                song = Song(
                    song_id,
                    item["title"],
                    item["artist"],
                    item["filename"],
                    item.get("cover_image")
                )

            music_player.history.add_song(song)

    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        raise RuntimeError(
            f"Could not load history.json: {error}"
        ) from error


# LOAD SAVED QUEUE
def load_queue():

    if not os.path.exists(QUEUE_FILE):
        save_queue()
        return

    try:
        with open(QUEUE_FILE, "r", encoding="utf-8") as file:
            queue_data = json.load(file)

        if not isinstance(queue_data, list):
            raise ValueError("queue.json must contain a JSON list.")

        for song_id in queue_data:

            song = next(
                (s for s in songs if s.song_id == int(song_id)),
                None
            )

            if song is not None:
                music_player.add_to_queue(song)

    except (json.JSONDecodeError, TypeError, ValueError) as error:
        raise RuntimeError(
            f"Could not load queue.json: {error}"
        ) from error