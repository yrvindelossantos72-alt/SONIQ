// ========================================
// GLOBAL VARIABLES
// ========================================

const songs = JSON.parse(
    document.getElementById("song-data").textContent
);

let currentSongIndex = 0;
let editingSongId = null;
let repeatMode = "off";

const player = document.getElementById("audio-player");


// ========================================
// CUSTOM PLAY / PAUSE CONTROL
// ========================================

const playPauseButton = document.getElementById("play-pause-button");

function updatePlayPauseButton() {

    if (player.paused) {

        playPauseButton.textContent = "▶";
        playPauseButton.title = "Play";
        playPauseButton.setAttribute("aria-label", "Play");

    } else {

        playPauseButton.textContent = "Ⅱ";
        playPauseButton.title = "Pause";
        playPauseButton.setAttribute("aria-label", "Pause");

    }

}

async function togglePlayback() {

    if (!player.src) {
        playTestSong();
        return;
    }

    if (player.paused) {

        try {
            await player.play();
        } catch (error) {
            console.error("Playback error:", error);
        }

    } else {

        player.pause();

    }

}

player.addEventListener("play", updatePlayPauseButton);
player.addEventListener("pause", updatePlayPauseButton);

updatePlayPauseButton();


// ========================================
// MUSIC PROGRESS BAR
// ========================================

const progressBar = document.getElementById("progress-bar");
const currentTimeDisplay = document.getElementById("current-time");
const durationDisplay = document.getElementById("duration");

function formatTime(seconds) {

    if (!Number.isFinite(seconds) || seconds < 0) {
        return "0:00";
    }

    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);

    return `${minutes}:${String(remainingSeconds).padStart(2, "0")}`;

}

function updateProgressFill(value) {

    progressBar.style.background =
        `linear-gradient(to right, #c69aff ${value}%, #49365f ${value}%)`;

}

player.addEventListener("timeupdate", function() {

    if (!Number.isFinite(player.duration) || player.duration <= 0) {
        return;
    }

    const progress = (player.currentTime / player.duration) * 100;

    progressBar.value = progress;
    updateProgressFill(progress);

    currentTimeDisplay.textContent = formatTime(player.currentTime);

});

player.addEventListener("loadedmetadata", function() {

    durationDisplay.textContent = formatTime(player.duration);

    currentTimeDisplay.textContent = "0:00";

    progressBar.value = 0;
    updateProgressFill(0);

});

player.addEventListener("durationchange", function() {

    durationDisplay.textContent = formatTime(player.duration);

});

progressBar.addEventListener("input", function() {

    if (!Number.isFinite(player.duration) || player.duration <= 0) {
        return;
    }

    const seekTime =
        (Number(progressBar.value) / 100) * player.duration;

    player.currentTime = seekTime;

    currentTimeDisplay.textContent = formatTime(seekTime);

    updateProgressFill(Number(progressBar.value));

});

player.addEventListener("loadstart", function() {

    progressBar.value = 0;

    currentTimeDisplay.textContent = "0:00";
    durationDisplay.textContent = "0:00";

    updateProgressFill(0);

});


// ========================================
// CONNECT PLAYLIST BUTTONS
// ========================================

document.querySelectorAll(".song-item").forEach((item) => {

    const index = Number(item.dataset.index);
    const song = songs[index];

    item.addEventListener("click", function() {
        playSong(index);
    });

    item.querySelector(".queue-button").addEventListener("click", function(event) {
        event.stopPropagation();
        addToQueue(index);
    });

    item.querySelector(".remove-song-btn").addEventListener("click", function(event) {
        event.stopPropagation();
        removeSong(song.id);
    });

    item.querySelector(".edit-song-btn").addEventListener("click", function(event) {
        event.stopPropagation();
        openEditModal(song.id);
    });

});


// ========================================
// SEARCH PLAYLIST
// ========================================

const searchInput = document.getElementById("playlist-search");
const noSearchResults = document.getElementById("no-search-results");

searchInput.addEventListener("input", function() {

    const searchTerm = this.value.trim().toLowerCase();

    const playlistItems = document.querySelectorAll(".song-item");

    let visibleSongs = 0;

    playlistItems.forEach((item) => {

        const title = item.querySelector(".song-text strong")
            .textContent.toLowerCase();

        const artist = item.querySelector(".song-text small")
            .textContent.toLowerCase();

        const matches =
            title.includes(searchTerm) ||
            artist.includes(searchTerm);

        item.style.display = matches ? "" : "none";

        if (matches) {
            visibleSongs++;
        }

    });

    noSearchResults.hidden = visibleSongs !== 0;

    if (songs.length === 0) {
        noSearchResults.textContent = "Your playlist is empty.";
        noSearchResults.hidden = false;
    } else {
        noSearchResults.textContent =
            "No songs found. Try another search.";
    }

});


// ========================================
// SORT PLAYLIST
// ========================================

const sortSelect = document.getElementById("playlist-sort");

sortSelect.addEventListener("change", sortPlaylist);

function sortPlaylist() {

    const songList = document.querySelector(".song-list");

    const playlistItems = Array.from(
        songList.querySelectorAll(".song-item")
    );

    const sortValue = sortSelect.value;

    playlistItems.sort((itemA, itemB) => {

        const songA = songs.find(
            song => song.id === Number(itemA.dataset.songId)
        );

        const songB = songs.find(
            song => song.id === Number(itemB.dataset.songId)
        );

        if (!songA || !songB) {
            return 0;
        }

        if (sortValue === "default") {
            return Number(itemA.dataset.index) -
                   Number(itemB.dataset.index);
        }

        if (sortValue === "title-asc") {
            return songA.title.localeCompare(
                songB.title,
                undefined,
                { sensitivity: "base" }
            );
        }

        if (sortValue === "title-desc") {
            return songB.title.localeCompare(
                songA.title,
                undefined,
                { sensitivity: "base" }
            );
        }

        if (sortValue === "artist-asc") {
            return songA.artist.localeCompare(
                songB.artist,
                undefined,
                { sensitivity: "base" }
            );
        }

        if (sortValue === "artist-desc") {
            return songB.artist.localeCompare(
                songA.artist,
                undefined,
                { sensitivity: "base" }
            );
        }

        return 0;

    });

    playlistItems.forEach(item => {
        songList.appendChild(item);
    });

}


// ========================================
// UPDATE ALBUM COVER
// ========================================

function updateAlbumCover(song) {

    const cover = document.getElementById("album-cover");

    if (song.cover_image) {

        cover.src = "/static/images/" + song.cover_image;
        cover.hidden = false;

        cover.onerror = function() {
            cover.hidden = true;
        };

    } else {

        cover.removeAttribute("src");
        cover.hidden = true;

    }

}


// ========================================
// PLAY SONG
// ========================================

async function playSong(index) {

    if (index < 0 || index >= songs.length) {
        return;
    }

    currentSongIndex = index;

    const song = songs[index];

    document.querySelectorAll(".song-item").forEach((item) => {

        item.classList.toggle(
            "active",
            Number(item.dataset.songId) === song.id
        );

    });

    player.src = "/static/music/" + song.filename;

    document.getElementById("song-title").textContent = song.title;
    document.getElementById("song-artist").textContent = song.artist;

    updateAlbumCover(song);

    try {
        await player.play();
    } catch (error) {
        console.error("Audio playback error:", error);
    }

    try {

        const response = await fetch(`/api/play/${song.id}`, {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Unable to record listening history.");
        }

        await displayHistory();

    } catch (error) {
        console.error("History API error:", error);
    }

}


// ========================================
// PLAY TEST SONG
// ========================================

function playTestSong() {

    if (songs.length === 0) {
        return;
    }

    playSong(0);

}


// ========================================
// SHUFFLE PLAY
// ========================================

function shuffleSong() {

    if (songs.length === 0) {
        alert("Your playlist is empty. Add some songs first!");
        return;
    }

    let randomIndex;

    if (songs.length === 1) {

        randomIndex = 0;

    } else {

        do {

            randomIndex = Math.floor(
                Math.random() * songs.length
            );

        } while (randomIndex === currentSongIndex);

    }

    playSong(randomIndex);

}


// ========================================
// REPEAT MODE
// ========================================

function toggleRepeat() {

    if (repeatMode === "off") {
        repeatMode = "all";
    }

    else if (repeatMode === "all") {
        repeatMode = "one";
    }

    else {
        repeatMode = "off";
    }

    const button = document.getElementById("repeat-button");

    if (repeatMode === "off") {

        button.textContent = "↻";
        button.title = "Repeat: OFF";
        button.classList.remove("repeat-active");

    }

    else if (repeatMode === "all") {

        button.textContent = "↻";
        button.title = "Repeat: ALL";
        button.classList.add("repeat-active");

    }

    else {

        button.textContent = "↻¹";
        button.title = "Repeat: ONE";
        button.classList.add("repeat-active");

    }

}


// ========================================
// GET NEXT QUEUED SONG
// ========================================

async function playQueuedSong() {

    const response = await fetch("/api/queue");

    if (!response.ok) {
        throw new Error("Unable to retrieve queue.");
    }

    const queue = await response.json();

    if (queue.length === 0) {
        return false;
    }

    const nextQueuedSong = queue[0];

    const removeResponse = await fetch("/api/queue/0", {
        method: "DELETE"
    });

    if (!removeResponse.ok) {
        throw new Error("Unable to remove queued song.");
    }

    const songIndex = songs.findIndex(
        song => song.id === nextQueuedSong.id
    );

    if (songIndex !== -1) {
        await playSong(songIndex);
    }

    await displayQueue();

    return true;

}


// ========================================
// NEXT SONG
// ========================================

async function nextSong() {

    if (songs.length === 0) {
        return;
    }

    try {

        const queuedSongPlayed = await playQueuedSong();

        if (queuedSongPlayed) {
            return;
        }

        if (currentSongIndex === songs.length - 1) {

            if (repeatMode === "all") {
                await playSong(0);
            }

            return;

        }

        await playSong(currentSongIndex + 1);

    } catch (error) {
        console.error("Next song error:", error);
    }

}


// ========================================
// PREVIOUS SONG
// ========================================

async function previousSong() {

    if (songs.length === 0) {
        return;
    }

    if (currentSongIndex === 0) {

        if (repeatMode === "all") {
            await playSong(songs.length - 1);
        }

        return;

    }

    await playSong(currentSongIndex - 1);

}


// ========================================
// HANDLE SONG END
// ========================================

async function handleSongEnded() {

    if (songs.length === 0) {
        return;
    }

    try {

        if (repeatMode !== "one") {

            const queuedSongPlayed = await playQueuedSong();

            if (queuedSongPlayed) {
                return;
            }

        }

        if (repeatMode === "one") {
            await playSong(currentSongIndex);
            return;
        }

        if (currentSongIndex === songs.length - 1) {

            if (repeatMode === "all") {
                await playSong(0);
            }

            return;

        }

        await playSong(currentSongIndex + 1);

    } catch (error) {
        console.error("Automatic playback error:", error);
    }

}

player.addEventListener("ended", handleSongEnded);


// ========================================
// ADD SONG TO QUEUE
// ========================================

async function addToQueue(index) {

    const song = songs[index];

    if (!song) {
        return;
    }

    try {

        const response = await fetch("/api/queue", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                song_id: song.id
            })

        });

        if (!response.ok) {
            throw new Error("Unable to add song to queue.");
        }

        await displayQueue();

    } catch (error) {
        console.error("Queue error:", error);
    }

}


// ========================================
// OPEN EDIT SONG MODAL
// ========================================

function openEditModal(songId) {

    const song = songs.find(song => song.id === songId);

    if (!song) {
        return;
    }

    editingSongId = songId;

    document.getElementById("edit-title").value = song.title;
    document.getElementById("edit-artist").value = song.artist;

    document.getElementById("edit-message").textContent = "";

    document.getElementById("edit-modal").hidden = false;

}


// ========================================
// CLOSE EDIT SONG MODAL
// ========================================

function closeEditModal() {

    document.getElementById("edit-modal").hidden = true;

    document.getElementById("edit-song-form").reset();

    editingSongId = null;

}

document.getElementById("cancel-edit")
    .addEventListener("click", closeEditModal);


// ========================================
// SAVE EDITED SONG
// ========================================

document.getElementById("edit-song-form")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        if (editingSongId === null) {
            return;
        }

        const title = document.getElementById("edit-title")
            .value.trim();

        const artist = document.getElementById("edit-artist")
            .value.trim();

        const message = document.getElementById("edit-message");

        if (!title || !artist) {
            message.textContent = "Please complete all fields.";
            return;
        }

        const saveButton = this.querySelector(
            'button[type="submit"]'
        );

        saveButton.disabled = true;
        message.textContent = "Saving changes...";

        try {

            const response = await fetch(
                `/api/songs/${editingSongId}`,
                {

                    method: "PUT",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        title: title,
                        artist: artist
                    })

                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to update song."
                );
            }

            const song = songs.find(
                song => song.id === editingSongId
            );

            if (song) {

                song.title = result.song.title;
                song.artist = result.song.artist;

                const playlistItem = document.querySelector(
                    `.song-item[data-song-id="${editingSongId}"]`
                );

                if (playlistItem) {

                    playlistItem.querySelector(
                        ".song-text strong"
                    ).textContent = song.title;

                    playlistItem.querySelector(
                        ".song-text small"
                    ).textContent = song.artist;

                }

                if (song.id === songs[currentSongIndex]?.id) {

                    document.getElementById("song-title").textContent =
                        song.title;

                    document.getElementById("song-artist").textContent =
                        song.artist;

                }

            }

            closeEditModal();

            searchInput.dispatchEvent(new Event("input"));

            sortPlaylist();

            alert("Song information updated successfully!");

            await displayQueue();
            await displayHistory();

        } catch (error) {

            message.textContent = error.message;

            console.error("Edit song error:", error);

        } finally {

            saveButton.disabled = false;

        }

    });


// ========================================
// REMOVE SONG FROM PLAYLIST
// ========================================

async function removeSong(songId) {

    const song = songs.find(song => song.id === songId);

    if (!song) {
        return;
    }

    const confirmed = confirm(
        `Are you sure you want to remove "${song.title}" from your playlist?`
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(`/api/songs/${songId}`, {
            method: "DELETE"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error || "Unable to remove song."
            );
        }

        alert("Song removed successfully!");

        window.location.reload();

    } catch (error) {

        alert(error.message);

        console.error("Remove song error:", error);

    }

}


// ========================================
// REMOVE SONG FROM QUEUE
// ========================================

async function removeFromQueue(index) {

    try {

        const response = await fetch(`/api/queue/${index}`, {
            method: "DELETE"
        });

        if (!response.ok) {
            throw new Error("Unable to remove song from queue.");
        }

        await displayQueue();

    } catch (error) {
        console.error("Remove queue error:", error);
    }

}


// ========================================
// DISPLAY QUEUE
// ========================================

async function displayQueue() {

    const queueList = document.getElementById("queue-list");

    try {

        const response = await fetch("/api/queue");

        if (!response.ok) {
            throw new Error("Unable to load queue.");
        }

        const playQueue = await response.json();

        queueList.innerHTML = "";

        if (playQueue.length === 0) {

            queueList.innerHTML = "<p>Your queue is empty.</p>";

            return;

        }

        playQueue.forEach((song, index) => {

            const item = document.createElement("div");

            item.className = "queue-item";

            const songName = document.createElement("span");

            songName.textContent =
                (index + 1) + ". " + song.title + " - " + song.artist;

            const removeButton = document.createElement("button");

            removeButton.textContent = "Remove";
            removeButton.type = "button";

            removeButton.addEventListener("click", function() {
                removeFromQueue(index);
            });

            item.appendChild(songName);
            item.appendChild(removeButton);

            queueList.appendChild(item);

        });

    } catch (error) {
        console.error("Display queue error:", error);
    }

}


// ========================================
// DISPLAY HISTORY
// ========================================

async function displayHistory() {

    const historyList = document.getElementById("history-list");

    try {

        const response = await fetch("/api/history");

        if (!response.ok) {
            throw new Error("Unable to load history.");
        }

        const playHistory = await response.json();

        historyList.innerHTML = "";

        if (playHistory.length === 0) {

            historyList.innerHTML = "<p>No songs played yet.</p>";

            return;

        }

        playHistory.forEach((song, index) => {

            const item = document.createElement("p");

            item.textContent =
                (index + 1) + ". " + song.title + " - " + song.artist;

            historyList.appendChild(item);

        });

    } catch (error) {
        console.error("Display history error:", error);
    }

}


// ========================================
// CLEAR HISTORY
// ========================================

async function clearHistory() {

    try {

        const response = await fetch("/api/history", {
            method: "DELETE"
        });

        if (!response.ok) {
            throw new Error("Unable to clear history.");
        }

        await displayHistory();

    } catch (error) {
        console.error("Clear history error:", error);
    }

}


// ========================================
// UPLOAD NEW SONG
// ========================================

document.getElementById("upload-form")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const form = this;

        const message = document.getElementById("upload-message");

        const formData = new FormData(form);

        message.textContent = "Uploading song...";

        try {

            const response = await fetch("/api/upload", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Upload failed."
                );
            }

            message.textContent = "Song uploaded successfully!";

            form.reset();

            window.location.reload();

        } catch (error) {

            message.textContent = error.message;

            console.error("Upload error:", error);

        }

    });


// ========================================
// USER ACCOUNT STATUS
// ========================================

async function loadAccountStatus() {

    const loggedOut = document.getElementById("logged-out");
    const loggedIn = document.getElementById("logged-in");
    const usernameDisplay = document.getElementById("account-username");

    try {

        const response = await fetch("/api/me");

        const data = await response.json();

        if (data.logged_in) {

            loggedOut.hidden = true;
            loggedIn.hidden = false;

            usernameDisplay.textContent = data.user.username;

        } else {

            loggedIn.hidden = true;
            loggedOut.hidden = false;

        }

    } catch (error) {

        console.error("Account status error:", error);

    }

}

loadAccountStatus();


// ========================================
// USER LOGOUT BUTTON
// ========================================

document.getElementById("logout-button")
    .addEventListener("click", async function() {

        try {

            const response = await fetch("/api/logout", {
                method: "POST"
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Logout failed.");
            }

            window.location.reload();

        } catch (error) {

            alert(error.message);

            console.error("Logout error:", error);

        }

    });


// ========================================
// LOAD QUEUE AND HISTORY
// ========================================

displayQueue();
displayHistory();