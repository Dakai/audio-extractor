#!/usr/bin/env python3
"""
Audio Extractor - A simple Windows app to extract audio from video files.
Uses ffmpeg for conversion. Can be built as a Windows executable using PyInstaller.
"""

import os
import sys
import subprocess
import threading
import urllib.request
import zipfile
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path


class AudioExtractorApp:
    FFMPEG_URL = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
    SUPPORTED_FORMATS = {
        "MP3": "mp3",
        "WAV": "wav",
        "AAC": "aac",
        "FLAC": "flac",
        "OGG": "ogg",
        "M4A": "m4a",
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Audio Extractor")
        self.root.geometry("600x500")
        self.root.minsize(500, 400)

        self.ffmpeg_path = None
        self.input_file = None

        self._create_ui()
        self._check_ffmpeg_async()

    def _create_ui(self):
        # Main frame with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky="nsew")

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # Title
        title_label = ttk.Label(
            main_frame, text="Audio Extractor", font=("Helvetica", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # FFmpeg status
        self.ffmpeg_status = ttk.Label(
            main_frame, text="Checking FFmpeg...", foreground="orange"
        )
        self.ffmpeg_status.grid(row=1, column=0, columnspan=3, pady=(0, 10))

        # Input file section
        ttk.Label(main_frame, text="Video File:").grid(
            row=2, column=0, sticky=tk.W, pady=5
        )

        self.input_entry = ttk.Entry(main_frame, state="readonly")
        self.input_entry.grid(row=2, column=1, sticky="ew", padx=5)

        ttk.Button(main_frame, text="Browse", command=self._browse_input).grid(
            row=2, column=2, sticky=tk.W
        )

        # Output format section
        ttk.Label(main_frame, text="Output Format:").grid(
            row=3, column=0, sticky=tk.W, pady=5
        )

        self.format_var = tk.StringVar(value="MP3")
        format_combo = ttk.Combobox(
            main_frame,
            textvariable=self.format_var,
            values=list(self.SUPPORTED_FORMATS.keys()),
            state="readonly",
            width=10,
        )
        format_combo.grid(row=3, column=1, sticky=tk.W, padx=5)

        # Output file section
        ttk.Label(main_frame, text="Output File:").grid(
            row=4, column=0, sticky=tk.W, pady=5
        )

        self.output_entry = ttk.Entry(main_frame, state="readonly")
        self.output_entry.grid(row=4, column=1, sticky="ew", padx=5)

        ttk.Button(main_frame, text="Browse", command=self._browse_output).grid(
            row=4, column=2, sticky=tk.W
        )

        # Extract button
        self.extract_btn = ttk.Button(
            main_frame,
            text="Extract Audio",
            command=self._extract_audio,
            state="disabled",
        )
        self.extract_btn.grid(row=5, column=0, columnspan=3, pady=20)

        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode="indeterminate", length=400)
        self.progress.grid(row=6, column=0, columnspan=3, pady=(0, 10))
        self.progress.grid_remove()

        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready")
        self.status_label.grid(row=7, column=0, columnspan=3)

        # Log area
        ttk.Label(main_frame, text="Log:").grid(
            row=8, column=0, sticky=tk.W, pady=(10, 5)
        )

        self.log_area = scrolledtext.ScrolledText(
            main_frame, height=8, wrap=tk.WORD, state="disabled"
        )
        self.log_area.grid(row=9, column=0, columnspan=3, sticky="nsew", pady=5)
        main_frame.rowconfigure(9, weight=1)

    def _log(self, message):
        self.log_area.configure(state="normal")
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.configure(state="disabled")

    def _check_ffmpeg_async(self):
        thread = threading.Thread(target=self._check_and_setup_ffmpeg)
        thread.daemon = True
        thread.start()

    def _check_and_setup_ffmpeg(self):
        """Check for ffmpeg and download if not present."""
        self._log("Checking for FFmpeg...")

        # Check if ffmpeg is in system PATH
        if self._find_ffmpeg_in_path():
            self.root.after(0, self._ffmpeg_ready, "ffmpeg")
            return

        # Check for bundled ffmpeg
        app_dir = (
            Path(sys.executable).parent
            if getattr(sys, "frozen", False)
            else Path(__file__).parent
        )
        local_ffmpeg = app_dir / "ffmpeg" / "ffmpeg.exe"

        if local_ffmpeg.exists():
            self.ffmpeg_path = str(local_ffmpeg)
            self._log(f"Found bundled FFmpeg: {self.ffmpeg_path}")
            self.root.after(0, self._ffmpeg_ready, self.ffmpeg_path)
            return

        # Download ffmpeg
        self.root.after(
            0,
            lambda: self.ffmpeg_status.configure(
                text="Downloading FFmpeg... (one-time setup)", foreground="blue"
            ),
        )
        self._log("FFmpeg not found. Downloading...")

        try:
            self._download_ffmpeg(app_dir)
            if local_ffmpeg.exists():
                self.ffmpeg_path = str(local_ffmpeg)
                self._log("FFmpeg downloaded successfully!")
                self.root.after(0, self._ffmpeg_ready, self.ffmpeg_path)
            else:
                raise Exception("FFmpeg extraction failed")
        except Exception as e:
            self._log(f"Error downloading FFmpeg: {e}")
            self.root.after(0, self._ffmpeg_error, str(e))

    def _find_ffmpeg_in_path(self):
        """Check if ffmpeg is available in system PATH."""
        try:
            subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                check=True,
                creationflags=subprocess.CREATE_NO_WINDOW
                if sys.platform == "win32"
                else 0,
            )
            self.ffmpeg_path = "ffmpeg"
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    def _download_ffmpeg(self, target_dir):
        """Download and extract ffmpeg."""
        import tempfile

        ffmpeg_dir = target_dir / "ffmpeg"
        ffmpeg_dir.mkdir(exist_ok=True)

        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = Path(tmpdir) / "ffmpeg.zip"

            # Download
            self._log(f"Downloading from {self.FFMPEG_URL}")
            urllib.request.urlretrieve(self.FFMPEG_URL, zip_path)
            self._log("Download complete. Extracting...")

            # Extract
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(tmpdir)

            # Find extracted ffmpeg
            extracted_dir = Path(tmpdir)
            for subdir in extracted_dir.iterdir():
                if subdir.is_dir() and subdir.name.startswith("ffmpeg"):
                    ffmpeg_exe = subdir / "bin" / "ffmpeg.exe"
                    if ffmpeg_exe.exists():
                        import shutil

                        shutil.copy2(ffmpeg_exe, ffmpeg_dir / "ffmpeg.exe")
                        break

    def _ffmpeg_ready(self, path):
        self.ffmpeg_path = path
        self.ffmpeg_status.configure(text="FFmpeg ready", foreground="green")
        self.extract_btn.configure(state="normal")
        self._log(f"FFmpeg ready: {path}")

    def _ffmpeg_error(self, error):
        self.ffmpeg_status.configure(text=f"FFmpeg error: {error}", foreground="red")
        messagebox.showerror(
            "FFmpeg Error",
            f"Failed to setup FFmpeg: {error}\n\n"
            "Please install FFmpeg manually or check your internet connection.",
        )

    def _browse_input(self):
        filetypes = [
            (
                "Video files",
                "*.mp4 *.avi *.mkv *.mov *.wmv *.flv *.webm *.m4v *.mpg *.mpeg *.3gp *.ts",
            ),
            ("All files", "*.*"),
        ]
        filename = filedialog.askopenfilename(
            title="Select Video File", filetypes=filetypes
        )
        if filename:
            self.input_file = filename
            self.input_entry.configure(state="normal")
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, filename)
            self.input_entry.configure(state="readonly")

            # Auto-suggest output filename
            input_path = Path(filename)
            output_ext = self.SUPPORTED_FORMATS[self.format_var.get()]
            suggested_output = input_path.with_suffix(f".{output_ext}")

            self.output_entry.configure(state="normal")
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, str(suggested_output))
            self.output_entry.configure(state="readonly")

            self._log(f"Selected input: {filename}")

    def _browse_output(self):
        if not self.input_file:
            messagebox.showwarning(
                "No Input", "Please select an input video file first."
            )
            return

        ext = self.SUPPORTED_FORMATS[self.format_var.get()]
        filename = filedialog.asksaveasfilename(
            title="Save Audio As",
            defaultextension=f".{ext}",
            filetypes=[(f"{self.format_var.get()} files", f"*.{ext}")],
        )
        if filename:
            self.output_entry.configure(state="normal")
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, filename)
            self.output_entry.configure(state="readonly")
            self._log(f"Selected output: {filename}")

    def _extract_audio(self):
        if not self.input_file:
            messagebox.showwarning("No Input", "Please select a video file.")
            return

        output_file = self.output_entry.get()
        if not output_file:
            messagebox.showwarning("No Output", "Please specify an output file.")
            return

        self.extract_btn.configure(state="disabled")
        self.progress.grid()
        self.progress.start()
        self.status_label.configure(text="Extracting audio...")

        thread = threading.Thread(
            target=self._do_extraction, args=(self.input_file, output_file)
        )
        thread.daemon = True
        thread.start()

    def _do_extraction(self, input_file, output_file):
        """Perform the actual audio extraction."""
        try:
            ext = Path(output_file).suffix.lower().lstrip(".")

            # Build ffmpeg command
            cmd = [
                self.ffmpeg_path,
                "-i",
                input_file,
                "-vn",  # No video
                "-y",  # Overwrite output
            ]

            # Add format-specific options
            if ext == "mp3":
                cmd.extend(["-codec:a", "libmp3lame", "-q:a", "2"])
            elif ext == "aac":
                cmd.extend(["-codec:a", "aac", "-b:a", "192k"])
            elif ext == "ogg":
                cmd.extend(["-codec:a", "libvorbis", "-q:a", "4"])
            elif ext == "flac":
                cmd.extend(["-codec:a", "flac"])
            elif ext == "wav":
                cmd.extend(["-codec:a", "pcm_s16le"])
            elif ext == "m4a":
                cmd.extend(["-codec:a", "aac", "-b:a", "192k"])

            cmd.append(output_file)

            self._log(f"Running: {' '.join(cmd)}")

            # Run ffmpeg
            creationflags = (
                subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            result = subprocess.run(
                cmd, capture_output=True, text=True, creationflags=creationflags
            )

            if result.returncode == 0:
                self.root.after(0, self._extraction_success, output_file)
            else:
                error_msg = result.stderr if result.stderr else "Unknown error"
                self.root.after(0, self._extraction_error, error_msg)

        except Exception as e:
            self.root.after(0, self._extraction_error, str(e))

    def _extraction_success(self, output_file):
        self.progress.stop()
        self.progress.grid_remove()
        self.extract_btn.configure(state="normal")
        self.status_label.configure(text="Extraction complete!")
        self._log(f"Success! Audio saved to: {output_file}")
        messagebox.showinfo(
            "Success", f"Audio extracted successfully!\n\nSaved to:\n{output_file}"
        )

    def _extraction_error(self, error):
        self.progress.stop()
        self.progress.grid_remove()
        self.extract_btn.configure(state="normal")
        self.status_label.configure(text="Extraction failed")
        self._log(f"Error: {error}")
        messagebox.showerror("Extraction Failed", f"Error extracting audio:\n\n{error}")


def main():
    root = tk.Tk()

    # Set DPI awareness for Windows
    if sys.platform == "win32":
        try:
            from ctypes import windll

            windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    app = AudioExtractorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
