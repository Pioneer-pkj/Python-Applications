import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import threading

from downloader import VideoDownloader

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")



class YoutubeDownloaderAPP:

    def __init__(self, root):
        self.root = root
        self.root.title("Video Downloader")
        self.root.geometry("900x750")
        self.engine = VideoDownloader()
        self.folder = os.path.expanduser("~/Downloads")
        ctk.CTkLabel(root,
                    text="VIDEO DOWNLOADER",
                    font=("Arial", 25, "bold")).pack(pady=25)
        self.url = ctk.CTkEntry(root,
                                width=450,
                                placeholder_text="Enter authorised video URL")
        self.url.pack(pady=15)
        self.quality = ctk.CTkOptionMenu(root,
                                          values=["360p", "480p", "720p", "1080p"])
        self.quality.pack(pady=10)
        self.location = ctk.CTkButton(root, text="Choose Download Folder", command=self.choose_folder)
        self.location.pack(pady=15)
        self.download_btn = ctk.CTkButton(root, text="Download Video", command=self.start_download)
        self.download_btn.pack(pady=15)
        self.progress = ctk.CTkProgressBar(root, width=400)
        self.progress.pack(pady=15)
        self.progress.set(0)
        self.status = ctk.CTkLabel(root, text="Ready to Download")
        self.status.pack(pady=10)
        self.audio_button = ctk.CTkButton(root, text="EXTRACT MP3", command=self.extract_audio)
        self.audio_button.pack(pady=15)
        self.last_file = None

    def choose_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder = folder

    def start_download(self):
        url = self.url.get().strip()
        if not url:
            messagebox.showerror("Error", "Enter a video URL")
            return
        quality = self.quality.get()
        self.progress.set(0)
        self.status.configure(text="Starting download...")
        self.download_btn.configure(state="disabled")
        threading.Thread(target=self.download_worker, args=(url, quality), daemon=True).start()

    def download_worker(self, url, quality):
        try:
            filepath = self.engine.download(
                url,
                self.folder,
                lambda p: self.root.after(0, self.update_progress, p),
                quality=quality,
            )
            self.last_file = filepath
            self.root.after(0, self.download_complete, filepath)
        except Exception as error:
            self.root.after(0, self.download_error, str(error))

        # messagebox.showinfo("Download", "Next step: connect an authorized video download source.")
    def update_progress(self, value):
        self.progress.set(value)
        self.status.configure(text=f"Downloading : {value * 100:.1f}%")
    
    def download_complete(self, filepath):
        self.download_btn.configure(state="normal")
        self.status.configure(text="Download Complete!")
        messagebox.showinfo("Success", f"Video saved successfully : \n{filepath}")
    
    def download_error(self, error):
        self.download_btn.configure(state="normal")
        self.status.configure(text="Download failed")
        messagebox.showerror("Error", error)

    def extract_audio(self):
        if not self.last_file:
            messagebox.showwarning("warning", "Download video first")
            return 
        threading.Thread(target=self.audio_worker, daemon=True).start()
    
    def audio_worker(self):
        try:
            out = self.engine.extract_audio(self.last_file)
            self.root.after(0, lambda path=out: messagebox.showinfo("Success", f"MP3 created: \n{path}"))
        except Exception as error:
            self.root.after(0, lambda msg=str(error): messagebox.showerror("Error", msg))


if __name__ == '__main__':
    root = ctk.CTk()
    app = YoutubeDownloaderAPP(root)
    root.mainloop()
