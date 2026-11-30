
class CircularDoublyLinkedList:

    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0


    def add_song(self, song):

        from data_structures.node import Node

        new_node = Node(song)

        if self.head is None:

            self.head = new_node
            self.tail = new_node

            new_node.next = new_node
            new_node.prev = new_node

            self.current = new_node

        else:

            new_node.prev = self.tail
            new_node.next = self.head

            self.tail.next = new_node
            self.head.prev = new_node

            self.tail = new_node

        self.size += 1

    def display_songs(self):

        if self.head is None:
            print("Playlist is empty.")
            return

        current_node = self.head

        while True:
            print(current_node.song)
            current_node = current_node.next

            if current_node == self.head:
                break

    def next_song(self):

        if self.current is None:
            print("Playlist is empty.")
            return None

        self.current = self.current.next

        return self.current.song

    def previous_song(self):

        if self.current is None:
            print("Playlist is empty.")
            return None

        self.current = self.current.prev

        return self.current.song

    def remove_song(self, song_id):

        if self.head is None:
            print("Playlist is empty.")
            return False

        current_node = self.head

        while True:

            if current_node.song.song_id == song_id:

                if self.size == 1:
                    self.head = None
                    self.tail = None
                    self.current = None

                else:
                    current_node.prev.next = current_node.next
                    current_node.next.prev = current_node.prev

                    if current_node == self.head:
                        self.head = current_node.next

                    if current_node == self.tail:
                        self.tail = current_node.prev

                    if current_node == self.current:
                        self.current = current_node.next

                self.size -= 1
                return True

            current_node = current_node.next

            if current_node == self.head:
                break

        return False

    def search_song(self, song_id):

        if self.head is None:
            return None

        current_node = self.head

        while True:

            if current_node.song.song_id == song_id:
                return current_node.song

            current_node = current_node.next

            if current_node == self.head:
                break

        return None

    def update_song(self, song_id, new_title, new_artist, new_filename):

        song = self.search_song(song_id)

        if song is None:
            return False

        song.title = new_title
        song.artist = new_artist
        song.filename = new_filename

        return True

    def get_size(self):
        return self.size

    def set_current_song(self, song_id):

        if self.head is None:
            return False

        current_node = self.head

        while True:

            if current_node.song.song_id == song_id:
                self.current = current_node
                return True

            current_node = current_node.next

            if current_node == self.head:
                break

        return False


    
    