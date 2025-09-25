import os
from text_to_audio import text_to_speech_file
import time
import subprocess


def text_to_audio(folder):
    """Convert desc.txt → audio.mp3 using your TTS"""
    print("TTA - ", folder)
    with open(f"user_uploads/{folder}/desc.txt", "r", encoding="utf-8") as f:
        text = f.read()
    print(text, folder)
    text_to_speech_file(text, folder)


def generate_input_file(folder):
    """Create input.txt with all mp4 files in ffmpeg concat format"""
    folder_path = os.path.join("user_uploads", folder)
    input_file = os.path.join(folder_path, "input.txt")

    # collect mp4 files
    mp4_files = [f for f in os.listdir(folder_path) if f.endswith(".mp4")]
    mp4_files.sort()  # ensures 1.mp4, 2.mp4, 3.mp4 order

    if not mp4_files:
        print(f"❌ No mp4 files found in {folder_path}")
        return None

    with open(input_file, "w", encoding="utf-8") as f:
        for file in mp4_files:
            abs_path = os.path.abspath(os.path.join(folder_path, file))
            f.write(f"file '{abs_path}'\n")

    print(f"✅ input.txt created at: {input_file}")
    return input_file


def create_reel(folder):
    """Combine input.txt + audio.mp3 into final reel"""
    folder_path = os.path.join("user_uploads", folder)

    # auto-generate input.txt
    input_txt = generate_input_file(folder)
    if not input_txt:
        return

    audio_path = os.path.join(folder_path, "audio.mp3")
    output_path = os.path.join("static", "reels", f"{folder}.mp4")

    command = f'''ffmpeg -f concat -safe 0 -i "{input_txt}" -i "{audio_path}" \
-vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black" \
-c:v libx264 -c:a aac -shortest -r 30 -pix_fmt yuv420p "{output_path}"'''

    print("▶️ Running ffmpeg for:", folder)
    subprocess.run(command, shell=True, check=True)
    print("✅ Reel created:", output_path)


if __name__ == "__main__":
    while True:
        print("Processing queue...")
        with open("done.txt", "r", encoding="utf-8") as f:
            done_folders = [line.strip() for line in f.readlines()]

        folders = os.listdir("user_uploads")
        for folder in folders:
            if folder not in done_folders:
                text_to_audio(folder)   # Generate audio.mp3 from desc.txt
                create_reel(folder)     # Generate reel (video + audio)
                with open("done.txt", "a", encoding="utf-8") as f:
                    f.write(folder + "\n")
        time.sleep(4)
