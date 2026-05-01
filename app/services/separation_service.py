import os
import uuid
import shutil
import zipfile
import subprocess
import logging
import sys
#from app.separator import separate_audio
from app.utils import get_file_hash

logger = logging.getLogger("ml_music")

def separate_audio(input_path, output_path):
    input_path = os.path.abspath(input_path)
    output_path = os.path.abspath(output_path)

    cmd = [
        sys.executable,
        "-m", "demucs",
        "-n", "htdemucs",
        "-o", output_path,
        input_path
    ]

    logger.info(f"CMD: {cmd}")

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    try:
        # читаем вывод + ставим таймаут 15 минут
        for line in process.stdout:
            logger.info(f"[demucs] {line.strip()}")

        process.wait(timeout=15 * 60)  # 15 минут

    except subprocess.TimeoutExpired:
        process.kill()
        logger.error("Demucs timeout (15 minutes exceeded)")
        raise TimeoutError("Demucs processing timed out (15 minutes)")

    finally:
        if process.stdout:
            process.stdout.close()

    if process.returncode != 0:
        raise Exception("Demucs failed")

def has_result(path: str) -> bool:
    if not os.path.exists(path):
        return False

    for root, _, files in os.walk(path):
        if any(f.endswith(".wav") for f in files):
            return True
    return False


def convert_audio(input_file, output_file):
    cmd = [
        "ffmpeg",
        "-y",
        "-i", input_file,
        output_file
    ]

    result = subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    if result.returncode != 0:
        raise RuntimeError("FFmpeg conversion failed")


def process_audio(file, upload_dir, output_dir, format="wav", base_url="http://127.0.0.1:8000"):
    MAX_FILE_SIZE = 100 * 1024 * 1024

    safe_name = f"{uuid.uuid4().hex}_{os.path.basename(file.filename)}"
    temp_path = os.path.join(upload_dir, safe_name)

    size = 0
    with open(temp_path, "wb") as f:
        while chunk := file.file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_FILE_SIZE:
                f.close()
                os.remove(temp_path)
                raise ValueError("File too large")
            f.write(chunk)

    file_hash = get_file_hash(temp_path)

    ext = os.path.splitext(file.filename)[1].lower()
    input_path = os.path.join(upload_dir, f"{file_hash}{ext}")
    output_path = os.path.join(output_dir, file_hash)

    os.replace(temp_path, input_path)

    if not has_result(output_path):
        os.makedirs(output_path, exist_ok=True)

        try:
            separate_audio(input_path, output_path)
        except Exception as e:
            if os.path.exists(output_path):
                shutil.rmtree(output_path)
            raise RuntimeError("Demucs failed") from e

    if not has_result(output_path):
        raise RuntimeError("No stems generated")

    stems = {}

    for root, _, files in os.walk(output_path):
        for f in files:
            if f.endswith(".wav"):
                name = os.path.splitext(f)[0].lower()
                wav_path = os.path.join(root, f)

                if format == "wav":
                    final_path = wav_path
                else:
                    new_file = f"{name}.{format}"
                    final_path = os.path.join(root, new_file)

                    if not os.path.exists(final_path):
                        convert_audio(wav_path, final_path)

                rel = os.path.relpath(final_path, output_dir)
                stems[name] = f"{base_url}/files/{rel.replace(os.sep, '/')}"

    zip_path = os.path.join(output_path, "stems.zip")

    with zipfile.ZipFile(zip_path, "w") as zipf:
        for root, _, files in os.walk(output_path):
            for f in files:
                if f.endswith(format):
                    zipf.write(os.path.join(root, f), arcname=f)

    return {
        "hash": file_hash,
        "stems": stems,
        "zip": f"{base_url}/files/{file_hash}/stems.zip"
    }