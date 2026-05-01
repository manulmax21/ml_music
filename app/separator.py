import subprocess
import sys
import logging
import os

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

    for line in process.stdout:
        logger.info(f"[demucs] {line.strip()}")

    process.wait()

    if process.returncode != 0:
        raise Exception("Demucs failed")