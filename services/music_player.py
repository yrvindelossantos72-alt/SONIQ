from data_structures.circular_doubly_linked_list import CircularDoublyLinkedList
from data_structures.queue import Queue
from data_structures.history import History


class MusicPlayer:

    def __init__(self):
        self.playlist = CircularDoublyLinkedList()
        self.play_queue = Queue()
        self.history = History()
        self.current_song = None

    def add_song(self, song):
        self.playlist.add_song(song)

    def add_to_queue(self, song):
        self.play_queue.enqueue(song)

    def play_song(self, song):
        if song is None:
            return None
        
        self.current_song = song
        self.playlist.set_current_song(song.song_id)
        self.history.add_song(song)

        return song

    def play_next(self):

        if not self.play_queue.is_empty():
            song = self.play_queue.dequeue()
        else:
            song = self.playlist.next_song()

        return self.play_song(song)

    def play_previous(self):
        song = self.playlist.previous_song()
        return self.play_song(song)