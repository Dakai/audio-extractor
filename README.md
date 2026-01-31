# Audio Extractor

A simple Windows application to extract audio from video files. Built with Python and tkinter.

## Features

- Extract audio from any video format supported by FFmpeg
- Multiple output formats: MP3, WAV, AAC, FLAC, OGG, M4A
- Automatic FFmpeg download (one-time setup)
- Simple, user-friendly interface
- Single executable file - no installation needed

## Usage

1. Download `AudioExtractor.exe` from the [Releases](../../releases) page
2. Run the executable
3. On first run, FFmpeg will be downloaded automatically (requires internet)
4. Select your video file
5. Choose output format and location
6. Click "Extract Audio"

## Building from Source

### Prerequisites

- Python 3.8 or higher
- pip

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Directly

```bash
python audio_extractor.py
```

### Build Executable

#### On Windows:

```bash
pyinstaller --onefile --windowed --name "AudioExtractor" audio_extractor.py
```

The executable will be in the `dist/` folder.

#### From Linux (Development Host):

Since the target is Windows but you're developing on Linux, you have several options:

**Option 1: GitHub Actions (Recommended)**

1. Push this repository to GitHub
2. GitHub Actions will automatically build the Windows executable
3. Download the `.exe` from the Actions artifacts or Releases page

**Option 2: Wine**

Install Wine and Python for Windows, then run:

```bash
./build.sh
```

**Option 3: Windows VM or Machine**

Transfer the source files to a Windows system and build there.

## How It Works

1. **FFmpeg Check**: On startup, the app checks for FFmpeg in:
   - System PATH
   - Bundled `ffmpeg/` directory
   - If not found, downloads from GitHub releases

2. **Audio Extraction**: Uses FFmpeg to extract audio with format-specific encoding:
   - MP3: LAME encoder, high quality (V2)
   - WAV: PCM 16-bit
   - AAC: 192kbps
   - FLAC: Lossless compression
   - OGG: Vorbis encoder
   - M4A: AAC in MP4 container

## Project Structure

```
.
├── audio_extractor.py      # Main application
├── requirements.txt        # Python dependencies
├── build.sh               # Build script for Linux
├── .github/
│   └── workflows/
│       └── build.yml      # GitHub Actions workflow
└── README.md
```

## Development

The app uses:
- **tkinter**: Native Windows UI
- **FFmpeg**: Audio/video processing
- **PyInstaller**: Create standalone executable

### Code Structure

- `AudioExtractorApp`: Main application class
- `_check_and_setup_ffmpeg()`: Downloads FFmpeg if needed
- `_extract_audio()`: Runs FFmpeg conversion
- Threading used for UI responsiveness during operations

## License

MIT License - Feel free to use and modify.

## Troubleshooting

**FFmpeg download fails:**
- Check internet connection
- Manually download FFmpeg and place `ffmpeg.exe` in an `ffmpeg/` folder next to the executable

**Extraction fails:**
- Ensure the video file isn't corrupted
- Check that you have write permissions to the output directory
- Try a different output format

**Antivirus warnings:**
- Some antivirus software may flag PyInstaller executables
- This is a known issue with false positives
- You can run the Python script directly if preferred
