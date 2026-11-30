
from data_structures.node import Node


class Queue:

    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, song):

        new_node = Node(song)

        if self.rear is None:
            self.front = new_node
            self.rear = new_node

        else:
            self.rear.next = new_node
            self.rear = new_node

        self.size += 1

    def dequeue(self):

        if self.is_empty():
            return None

        song = self.front.song
        self.front = self.front.next

        if self.front is None:
            self.rear = None

        self.size -= 1

        return song

    def is_empty(self):
        return self.front is None

    def get_size(self):
        return self.size

    def display_queue(self):

        if self.is_empty():
            print("Play queue is empty.")
            return

        current = self.front

        while current is not None:
            print(current.song)
            current = current.next

    # GET ALL SONGS IN QUEUE
    def get_queue(self):

        songs = []
        current = self.front

        while current:
            songs.append(current.song)
            current = current.next

        return songs
