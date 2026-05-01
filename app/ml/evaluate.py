import musdb
import museval
import numpy as np
import pandas as pd
from tqdm import tqdm

from app.separator import separate_audio
import os
import glob
import soundfile as sf

def load_estimates(path):
    stems = {}

    for stem in ["vocals", "drums", "bass", "other"]:
        files = glob.glob(f"{path}/**/*{stem}*.wav", recursive=True)
        if files:
            audio, sr = sf.read(files[0])
            stems[stem] = audio

    return stems

def evaluate_model(num_tracks=5, output_dir="eval_outputs"):

    mus = musdb.DB(root="data/musdb18", is_wav=True)
    tracks = mus.load_mus_tracks(subsets="test")[:num_tracks]

    results = []

    for track in tqdm(tracks):

        print(f"Processing {track.name}")

        track_out = os.path.join(output_dir, track.name)
        os.makedirs(track_out, exist_ok=True)

        # 1. inference
        separate_audio(track.path, track_out)

        # 2. load predictions
        estimates = load_estimates(track_out)

        # 3. ground truth
        references = {
            "vocals": track.targets["vocals"].audio,
            "drums": track.targets["drums"].audio,
            "bass": track.targets["bass"].audio,
            "other": track.targets["other"].audio,
        }

        # 4. evaluation
        scores = museval.evaluate(references, estimates)

        for stem in references.keys():

            sdr = np.mean([f["SDR"] for f in scores[stem]])
            sir = np.mean([f["SIR"] for f in scores[stem]])
            sar = np.mean([f["SAR"] for f in scores[stem]])

            results.append({
                "track": track.name,
                "stem": stem,
                "SDR": sdr,
                "SIR": sir,
                "SAR": sar
            })

    df = pd.DataFrame(results)

    return df.groupby("stem")[["SDR", "SIR", "SAR"]].mean()