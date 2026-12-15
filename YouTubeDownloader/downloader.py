import os
import shutil
import subprocess
import yt_dlp
import imageio_ffmpeg

class VideoDownloader:
    """Downloads videos in MP4 format and extracts MP3 audio."""

    def _find_ffmpeg(self):
        """Return path to an ffmpeg executable if available on PATH or via imageio-ffmpeg."""
        ffmpeg_path = shutil.which("ffmpeg")
        if ffmpeg_path:
            return ffmpeg_path
        try:
            return imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            return None

    def _build_ydl_options(self, folder, quality, progress_hook):
        """Build yt-dlp options that ensure an MP4 output file."""
        ffmpeg_path = self._find_ffmpeg()
        height = None
        if quality and isinstance(quality, str) and quality.endswith("p") and quality[:-1].isdigit():
            height = int(quality[:-1])

        if ffmpeg_path:
            if height:
                fmt = (
                    f"bestvideo[ext=mp4][height<={height}]+bestaudio[ext=m4a]/"
                    f"bestvideo[height<={height}]+bestaudio/"
                    f"best[ext=mp4][height<={height}]/best[height<={height}]"
                )
            else:
                fmt = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best[ext=mp4]/best"
        else:
            # Without ffmpeg, yt-dlp cannot merge separate streams or transcode,
            # so restrict selection to single-file progressive MP4 streams.
            fmt = f"best[ext=mp4][height<={height}]/best[ext=mp4]" if height else "best[ext=mp4]"

        options = {
            "format": fmt,
            "outtmpl": os.path.join(folder, "%(title)s.%(ext)s"),
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "progress_hooks": [progress_hook] if progress_hook else [],
        }

        if ffmpeg_path:
            options["ffmpeg_location"] = ffmpeg_path
            options["merge_output_format"] = "mp4"
            options["postprocessors"] = [
                {
                    "key": "FFmpegVideoConvertor",
                    "preferedformat": "mp4",
                }
            ]

        return options

    def download(self, url, folder, progress_callback=None, quality=None):
        """Download the video from url into folder as an MP4 file."""
        try:
            os.makedirs(folder, exist_ok=True)

            def progress_hook(data):
                if data.get("status") == "downloading" and progress_callback:
                    total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
                    downloaded = data.get("downloaded_bytes", 0)
                    if total > 0:
                        progress_callback(min(downloaded / total, 1.0))
                elif data.get("status") == "finished" and progress_callback:
                    progress_callback(1.0)

            options = self._build_ydl_options(folder, quality, progress_hook)
            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(url, download=True)
                requested = info.get("requested_downloads") or []
                filepath = requested[0].get("filepath") if requested else None
                if not filepath:
                    prepared = ydl.prepare_filename(info)
                    mp4_candidate = os.path.splitext(prepared)[0] + ".mp4"
                    filepath = mp4_candidate if os.path.exists(mp4_candidate) else prepared

            if not filepath or not os.path.exists(filepath):
                raise RuntimeError("Downloaded file could not be located on disk.")
            if not filepath.lower().endswith(".mp4"):
                raise RuntimeError(
                    f"Downloaded file is not in MP4 format ({os.path.basename(filepath)}). "
                    "Install ffmpeg to convert non-MP4 streams to MP4."
                )

            return filepath
        except Exception as error:
            msg = str(error)
            if "Requested format is not available" in msg and not self._find_ffmpeg():
                raise Exception(
                    "Download failed: This video only offers separate video and audio streams "
                    "(no single combined MP4 file). Install ffmpeg (e.g. `brew install ffmpeg` "
                    "or `pip install imageio-ffmpeg`) so the streams can be merged into MP4."
                )
            raise Exception(f"Download failed: {error}")

    def extract_audio(self, input_file):
        """Extract an MP3 audio track from input_file using ffmpeg."""
        ffmpeg_path = self._find_ffmpeg()
        if not ffmpeg_path:
            raise RuntimeError(
                "ffmpeg is not installed (e.g. `brew install ffmpeg` or `pip install imageio-ffmpeg`); "
                "cannot extract MP3 audio."
            )

        output_file = os.path.splitext(input_file)[0] + ".mp3"
        subprocess.run(
            [
                ffmpeg_path,
                "-i",
                input_file,
                "-vn",
                "-q:a",
                "2",
                output_file,
            ],
            check=True,
        )
        return output_file


