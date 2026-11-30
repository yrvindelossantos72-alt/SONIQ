from flask import Blueprint, jsonify, request

from models import db
from song import Song


queue_bp = Blueprint("queue", __name__)


# SHARED SONIQ DATA
songs = None
music_player = None

save_queue = None
song_to_dict = None


def init_queue_routes(
    song_list,
    player,
    save_queue_func,
    song_to_dict_func
):
    global songs, music_player
    global save_queue, song_to_dict

    songs = song_list
    music_player = player

    save_queue = save_queue_func
    song_to_dict = song_to_dict_func

# GET QUEUE
@queue_bp.route("/api/queue", methods=["GET"])
def get_queue():

    queue = [
        song_to_dict(song)
        for song in music_player.play_queue.get_queue()
    ]

    return jsonify(queue)

# ADD SONG TO QUEUE
@queue_bp.route("/api/queue", methods=["POST"])
def add_to_queue():

    data = request.get_json(silent=True) or {}
    song_id = data.get("song_id")

    if song_id is None:
        return jsonify({"error": "Song ID is required"}), 400

    song = next(
        (song for song in songs if song.song_id == song_id),
        None
    )

    if song is None:
        return jsonify({"error": "Song not found"}), 404

    music_player.add_to_queue(song)
    save_queue()

    return jsonify({
        "message": "Song added to queue",
        "song": song_to_dict(song)
    }), 201

# REMOVE SONG FROM QUEUE
@queue_bp.route("/api/queue/<int:index>", methods=["DELETE"])
def remove_from_queue(index):

    queue = music_player.play_queue
    current_songs = queue.get_queue()

    if index < 0 or index >= len(current_songs):
        return jsonify({"error": "Invalid queue index"}), 404

    queue.front = None
    queue.rear = None
    queue.size = 0

    for i, song in enumerate(current_songs):
        if i != index:
            queue.enqueue(song)

    save_queue()

    return jsonify({"message": "Song removed from queue"})
