# YouTube Video Downloader

A desktop GUI application built with `customtkinter` and `yt-dlp` to download videos in MP4 format and extract MP3 audio.

## Features

- Download videos in **MP4** format with selectable quality (`360p`, `480p`, `720p`, `1080p`)
- Real-time download progress bar and status updates
- Choose custom download folder (defaults to `~/Downloads`)
- Extract **MP3** audio from the downloaded video using `ffmpeg`

## Requirements

- Python 3.10+
- `customtkinter`
- `yt-dlp`
- `imageio-ffmpeg` (or system `ffmpeg` on `PATH`) for merging high-resolution streams into MP4 and extracting MP3 audio

## Installation

```bash
python3 -m pip install customtkinter yt-dlp imageio-ffmpeg
```

## Usage

Run the application from the `YouTubeDownloader` directory:

```bash
python3 main.py
```

1. Paste a video URL into the input field.
2. Select your preferred quality (`360p`–`1080p`).
3. (Optional) Click **Choose Download Folder** to change the output directory.
4. Click **Download Video**.
5. Once downloaded, click **EXTRACT MP3** to save an MP3 copy alongside the video.

## Project Structure

- `main.py` — `YoutubeDownloaderAPP` GUI built with `customtkinter`
- `downloader.py` — `VideoDownloader` engine powered by `yt-dlp` and `ffmpeg`
- `__init__.py` — Package marker

## Building a Desktop App (macOS / Windows)

Package the app into a standalone executable using **PyInstaller** (run on macOS for `.app`, or on Windows for `.exe`):

```bash
python3 -m pip install pyinstaller
```

**macOS (`.app`):**
```bash
pyinstaller --noconfirm --windowed --name "YouTube Downloader" \
  --paths . \
  --collect-all customtkinter \
  --collect-all imageio_ffmpeg \
  main.py
```
Output: `dist/YouTube Downloader.app`

**Windows (`.exe`):**
```cmd
pyinstaller --noconfirm --windowed --name "YouTube Downloader" ^
  --paths . ^
  --collect-all customtkinter ^
  --collect-all imageio_ffmpeg ^
  main.py
```
Output: `dist\YouTube Downloader\YouTube Downloader.exe`
