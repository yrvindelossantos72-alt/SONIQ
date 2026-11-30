from flask import Blueprint, jsonify

from models import db
from models.song_model import SongModel
from models.history_model import HistoryModel


history_bp = Blueprint("history", __name__)


# SHARED SONIQ DATA
music_player = None
save_history = None


def init_history_routes(
    player,
    save_history_func
):
    global music_player, save_history

    music_player = player
    save_history = save_history_func

# GET LISTENING HISTORY
@history_bp.route("/api/history", methods=["GET"])
def get_history():

    try:
        history_records = (
            HistoryModel.query
            .order_by(
                HistoryModel.played_at.desc(),
                HistoryModel.history_id.desc()
            )
            .all()
        )

        history = []

        for record in history_records:

            song = db.session.get(
                SongModel,
                record.song_id
            ) if record.song_id is not None else None

            history.append({
                "id": record.song_id,
                "title": record.song_title,
                "artist": record.song_artist,
                "filename": song.filename if song else None,
                "cover_image": song.cover_image if song else None
            })

        return jsonify(history)

    except Exception as error:
        return jsonify({
            "error": f"Could not retrieve listening history: {error}"
        }), 500

# CLEAR LISTENING HISTORY
@history_bp.route("/api/history", methods=["DELETE"])
def clear_history():

    try:
        db.session.query(HistoryModel).delete()
        db.session.commit()

        music_player.history.clear_history()

        save_history()

    except Exception as error:
        db.session.rollback()

        return jsonify({
            "error": f"Could not clear listening history: {error}"
        }), 500

    return jsonify({
        "message": "Listening history cleared"
    })
