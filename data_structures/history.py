
from data_structures.node import Node


class History:

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def add_song(self, song):

        new_node = Node(song)

        if self.head is None:
            self.head = new_node
            self.tail = new_node

        else:
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1

    def display_history(self):

        if self.head is None:
            print("No listening history yet.")
            return

        current = self.head

        while current is not None:
            print(current.song)
            current = current.next

    def get_size(self):
        return self.size

    # GET ALL SONGS IN HISTORY
    def get_history(self):

        songs = []
        current = self.head

        while current:
            songs.append(current.song)
            current = current.next

        return songs

    # CLEAR LISTENING HISTORY
    def clear_history(self):

        self.head = None
        self.tail = None
        self.size = 0
