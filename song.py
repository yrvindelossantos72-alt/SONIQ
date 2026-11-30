class Song:

    def __init__(self, song_id, title, artist, filename, cover_image=None):
        self.song_id = song_id
        self.title = title
        self.artist = artist
        self.filename = filename
        self.cover_image = cover_image

    def __str__(self):
        return f"{self.title} - {self.artist}"
