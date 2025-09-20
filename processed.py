import yt_dlp
import os
import subprocess
import re

# ===== SETUP =====

# List of YouTube URLs to process
urls = [
    "https://www.youtube.com/watch?v=CFN5zHzEuGY&list=PLkDaE6sCZn6FNC6YRfRQc_FbeQrF8BwGI&index=11",
    "https://www.youtube.com/watch?v=_nvQKN8L1ZE"
]

# Ensure folders for raw and processed audio exist
raw_folder = "raw_audio"
processed_folder = "tortoise_ready"
os.makedirs(raw_folder, exist_ok=True)
os.makedirs(processed_folder, exist_ok=True)

# ===== FUNCTIONS =====

def sanitize_filename(filename):
    """Removes characters not allowed in file names."""
    return re.sub(r'[\/*?:"<>|]', "", filename)

def to_mono_16k(input_wav, output_wav):
    """
    Converts a WAV file to mono, 16kHz using ffmpeg.
    Required for Tortoise TTS compatibility.
    """
    cmd = [
        'ffmpeg', '-y',        # Overwrite output if exists
        '-i', input_wav,
        '-ac', '1',            # Set channels to mono
        '-ar', '16000',        # Set sample rate to 16kHz
        output_wav
    ]
    try:
        subprocess.run(cmd, check=True)
        print(f"Processed: {output_wav} (mono, 16kHz)")
    except FileNotFoundError:
        print("\nERROR: FFmpeg not found. Please install FFmpeg and add it to your PATH.\n")
        exit()
    except Exception as e:
        print(f"Unexpected error converting {input_wav}: {e}")

def extract_and_process_audios(urls):
    """
    Downloads each YouTube URL as WAV,
    then converts to mono 16kHz for TTS.
    """
    # yt-dlp settings for highest quality WAV
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(raw_folder, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
            'preferredquality': '192'
        }],
        'noplaylist': True,
        'quiet': False,
        'ignoreerrors': True
    }

    processed = []
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for url in urls:
            print(f"\nProcessing {url}")
            try:
                info = ydl.extract_info(url, download=True)
                if info is None:
                    print("--> Download error (skipped)")
                    continue
                title = sanitize_filename(info.get('title', 'audio'))
                source_file = os.path.join(raw_folder, title + ".wav")
                target_file = os.path.join(processed_folder, title + "_mono16k.wav")

                if not os.path.exists(source_file):
                    print(f'WARNING: File not found after download: {source_file}')
                    continue

                print(f'Found file: {source_file}')
                if os.path.exists(target_file):
                    print(f"Already processed: {target_file} (skipping)")
                else:
                    to_mono_16k(source_file, target_file)
                    processed.append(target_file)
            except Exception as e:
                print(f"Error processing {url}: {e}")
    return processed

# ===== MAIN EXECUTION =====

if __name__ == "__main__":
    print("Starting YouTube extraction and Tortoise TTS WAV preprocessing...\n")
    final_files = extract_and_process_audios(urls)
    print("\n--- PROCESSING SUMMARY ---")
    print(f"All mono 16kHz .wav files ready for Tortoise TTS are in the '{processed_folder}' folder:")
    for f in final_files:
        print("  -", f)
    print("\nDone! You can now use the processed files for your speech dataset or Tortoise TTS.")
