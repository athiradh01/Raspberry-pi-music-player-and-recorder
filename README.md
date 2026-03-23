# 🎵 Resonance – Music Player & Recorder

![Python](https://img.shields.io/badge/Python-3.x-blue)
![PyQt](https://img.shields.io/badge/UI-PyQt5-green)
![Audio](https://img.shields.io/badge/Audio-Pygame-orange)
![License](https://img.shields.io/badge/License-MIT-purple)

A sleek desktop app to play music and record audio — built with Python.

---

## 🚀 Features

- 🎧 Music playback with progress bar  
- 🎙️ Voice recording and playback  
- ⭐ Favorite songs system  
- 🔀 Shuffle mode  
- 🔁 Repeat mode  
- ⌨️ Keyboard controls (Enter to play)

---

## 🛠️ Tech Stack

- Python 3  
- PyQt / PySide (UI)  
- Pygame (audio playback)

---
## ⚡ Quick Start

```bash
git clone https://github.com/athiradh01/Raspberry-pi-music-player-and-recorder
cd Raspberry-pi-music-player-and-recorder

pip install -r requirements.txt
python main.py
```
---

## 📁 Project Structure

```
music_recorder_project/
├── main.py              # entry point
├── data/
│   └── library.json     # app data
├── music/               # user songs (ignored)
├── recordings/          # user recordings (ignored)
├── assets/              # images / demo gif
├── .gitignore
└── README.md
```
---

## ⚙️ Setup

```bash
git clone https://github.com/athiradh01/Raspberry-pi-music-player-and-recorder.git
cd Raspberry-pi-music-player-and-recorder
pip install -r requirements.txt
python main.py
```
---

## 📌 Notes

### 🎧 Supported Audio Formats

**Works out of the box (no extra setup required):**
- `.mp3`
- `.wav`
- `.ogg`
- `.opus`

**With `pydub` + `ffmpeg` installed:**
- `.flac`
- `.m4a` / `.aac`
- `.wma`
- `.aiff` / `.aif`
- `.mp4` (audio only)
- ✅ Basically any format supported by FFmpeg

---

## 🔮 Future Improvements

- 🎵 Playlist support
- 🌐 Bluetooth audio support
- 📱 Mobile version
- ☁️ Cloud sync
- 📷 Photo and Video support 

---

### ⚠️ Important

- `music/` and `recordings/` folders are **excluded from Git**
- Add your own `.mp3` or other audio files into the `music/` folder

---

### 🛠 Requirements (for extended format support)

Install dependencies:

```bash
pip install pydub
```

Install FFmpeg:

- macOS:
  ```bash
  brew install ffmpeg
  ```
- Ubuntu:
  ```bash
  sudo apt install ffmpeg
  ```
