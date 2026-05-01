1. docker compose up --build
2. open http://127.0.0.1:8000
3. upload song
4. get stems

## Evaluation results (MUSDB18, 5 tracks)

| Stem   | SDR  | SIR   | SAR  |
|--------|------|-------|------|
| vocals | 7.16 | 10.25 | 7.65 |
| drums  | 6.96 | 13.53 | 6.83 |
| bass   | 9.93 | 16.92 | 11.24 |
| other  | 5.39 | 8.20  | 5.69 |
### Notes
- Model: Demucs (htdemucs)
- Dataset: MUSDB18 (subset, 5 tracks)
- Metrics: SDR / SIR / SAR (computed via museval)

## Frontend Routes

- / → Upload interface (audio upload + processing)
- /table → Results table with stems and download links

## Pipeline

1. Audio upload (frontend or API)
2. File validation (format, size limit)
3. File hashing (caching mechanism)
4. Storage of input file
5. Demucs inference (htdemucs model)
6. Post-processing (WAV conversion via ffmpeg if needed)
7. Packaging stems into ZIP archive
8. Returning file URLs via API