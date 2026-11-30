from flask import Blueprint, render_template, redirect
from flask_login import current_user

from models import db
from models.song_model import SongModel
from models.user_model import UserModel


main_bp = Blueprint("main", __name__)


# SHARED SONIQ DATA
music_player = None
song_to_dict = None


def init_main_routes(player, song_to_dict_func):
    global music_player, song_to_dict

    music_player = player
    song_to_dict = song_to_dict_func

# LOGIN PAGE
@main_bp.route("/login")
def login_page():
    return render_template("login.html")

# REGISTRATION PAGE
@main_bp.route("/register")
def register_page():
    return render_template("register.html")

# HOME PAGE
@main_bp.route("/")
def home():

    if not current_user.is_authenticated:
        return redirect("/login")

    playlist = []

    current = music_player.playlist.head

    if current:
        start = current

        while True:
            playlist.append(song_to_dict(current.song))

            current = current.next

            if current == start:
                break

    return render_template("index.html", songs=playlist)


