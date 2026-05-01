import pandas as pd
import musdb
import museval
import numpy as np
import subprocess
import os
import sys
import soundfile as sf
import logging
from demucs.apply import apply_model
from demucs.pretrained import get_model

log = logging.getLogger("eval")
logging.basicConfig(level=logging.INFO)


# ===================== DEMUCS =====================
def separate_with_demucs(audio_path, out_dir):
    cmd = [
        sys.executable,
        "-m", "demucs",
        "-n", "htdemucs",
        "-o", out_dir,
        audio_path
    ]

    log.info(f"Running Demucs: {audio_path}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        log.error(result.stderr)
        raise RuntimeError("Demucs failed")

    log.info("Demucs finished")


# ===================== UTILS =====================
def to_stereo(x):
    x = np.asarray(x)

    if x.ndim == 1:
        x = np.stack([x, x], axis=-1)

    # (2, T) -> (T, 2)
    if x.shape[0] == 2 and x.shape[1] > x.shape[0]:
        x = x.T

    return x.astype(np.float32)


def load_estimates(est_dir):
    stems = ["vocals", "drums", "bass", "other"]
    out = {}

    for s in stems:
        p = os.path.join(est_dir, f"{s}.wav")
        if os.path.exists(p):
            audio, _ = sf.read(p)
            out[s] = to_stereo(audio)

    return out


# ===================== MAIN =====================
def evaluate_model(n_tracks=5):

    log.info("Loading MUSDB...")
    mus = musdb.DB(download=True)
    tracks = mus.tracks[:n_tracks]

    results = {s: {"SDR": [], "SIR": [], "SAR": []}
               for s in ["vocals", "drums", "bass", "other"]}

    os.makedirs("./tmp", exist_ok=True)

    for i, track in enumerate(tracks):
        log.info(f"Track {i+1}/{len(tracks)}: {track.name}")

        name = track.name.replace(" ", "_")
        mix_path = f"./tmp/{name}.wav"
        out_dir = f"./tmp/{name}"

        sf.write(mix_path, track.audio, track.rate)

        try:
            separate_with_demucs(mix_path, out_dir)
        except Exception as e:
            log.error(e)
            continue

        est_dir = os.path.join(out_dir, "htdemucs", name)

        if not os.path.exists(est_dir):
            for r, _, f in os.walk(out_dir):
                if "vocals.wav" in f:
                    est_dir = r
                    break

        estimates = load_estimates(est_dir)
        if not estimates:
            continue

        # ================= MUSDB TRACK EVAL =================
        try:
            track_scores = museval.eval_mus_track(track, estimates)
            df = track_scores.df

            log.info(df.columns)

            for _, row in df.iterrows():

                stem = row.get("target_name") or row.get("track")

                if stem not in results:
                    continue

                results[stem]["SDR"].append(row.get("SDR", 0))
                results[stem]["SIR"].append(row.get("SIR", 0))
                results[stem]["SAR"].append(row.get("SAR", 0))

        except Exception as e:
            log.error(f"museval failed: {e}")
            continue

        for _, row in df.iterrows():

            stem = row.get("target")

            if stem not in results:
                continue

            metric = row.get("metric")
            score = row.get("score")

            if metric == "SDR":
                results[stem]["SDR"].append(score)

            elif metric == "SIR":
                results[stem]["SIR"].append(score)

            elif metric == "SAR":
                results[stem]["SAR"].append(score)

    # ================= FINAL =================
    log.info("FINAL RESULTS")

    data = []
    for stem, m in results.items():
        data.append({
            "stem": stem,
            "SDR": float(np.mean(m["SDR"])) if m["SDR"] else 0,
            "SIR": float(np.mean(m["SIR"])) if m["SIR"] else 0,
            "SAR": float(np.mean(m["SAR"])) if m["SAR"] else 0,
        })

    return pd.DataFrame(data)