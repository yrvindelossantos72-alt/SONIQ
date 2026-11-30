from song import Song
from data_structures.circular_doubly_linked_list import CircularDoublyLinkedList
from data_structures.queue import Queue
from data_structures.history import History
from services.music_player import MusicPlayer

playlist = CircularDoublyLinkedList()

song1 = Song(1, "Perfect", "Ed Sheeran", "perfect.mp3")
song2 = Song(2, "Photograph", "Ed Sheeran", "photograph.mp3")
song3 = Song(3, "Happier", "Ed Sheeran", "happier.mp3")

playlist.add_song(song1)
playlist.add_song(song2)
playlist.add_song(song3)

print("Songs added:", playlist.size)

# ADD SONGS
print("\nYour Playlist:")
playlist.display_songs()

# NEXT SONGS
print("\nNext Song:")
print(playlist.next_song())

# PREVIOUS SONGS
print("\nPrevious Song:")
print(playlist.previous_song())

# REMOVE SONGS
print("\nRemoving Photograph:")
print(playlist.remove_song(2))

# DISPLAY SONGS
print("\nUpdated Playlist:")
playlist.display_songs()

# SEARCH SONGS
print("\nSearching for Song ID 3:")
result = playlist.search_song(3)

if result:
    print("Found:", result)
else:
    print("Song not found.")

print("\nUpdating Song ID 3:")

if playlist.update_song(
    3,
    "Happier",
    "Ed Sheeran",
    "happier.mp3"
):
    print("Song updated successfully!")

print(playlist.search_song(3))

# TOTAL SONGS
print("\nTotal Songs:", playlist.get_size())

# SONG QUEUE
print("\n--- QUEUE TEST ---")

play_queue = Queue()

play_queue.enqueue(song1)
play_queue.enqueue(song2)
play_queue.enqueue(song3)

print("Queue size:", play_queue.get_size())

print("First song to play:", play_queue.dequeue())

print("Remaining songs:", play_queue.get_size())

print("\nSongs Waiting in Queue:")
play_queue.display_queue()

# LISTENING HISTORY
print("\n--- MUSIC HISTORY TEST ---")

history = History()

history.add_song(song1)
history.add_song(song2)
history.add_song(song3)

print("History size:", history.get_size())

print("\nRecently Played Songs:")
history.display_history()

# MUSIC PLAYER
print("\n--- MUSIC PLAYER TEST ---")

player = MusicPlayer()

player.add_song(song1)
player.add_song(song2)
player.add_song(song3)

player.add_to_queue(song3)

print("\nPlaying First Song:")
print(player.play_song(song1))

print("\nPlaying Next (Queue):")
print(player.play_next())

print("\nPlaying Previous:")
print(player.play_previous())

print("\nMusic History:")
player.history.display_history()