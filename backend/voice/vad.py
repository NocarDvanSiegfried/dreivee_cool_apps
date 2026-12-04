from pathlib import Path

import numpy as np
import sherpa_onnx

from .overlap import RATE


MODEL_PATH = Path("/opt/voice-models/silero_vad.onnx")
GROQ_SPEECH_THRESHOLD = 0.65


def utterances(samples, *, threshold=None):
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(MODEL_PATH)
    config = sherpa_onnx.VadModelConfig()
    config.silero_vad.model = str(MODEL_PATH)
    config.silero_vad.min_silence_duration = 0.35
    config.silero_vad.min_speech_duration = 0.15
    if threshold is not None:
        config.silero_vad.threshold = threshold
    config.sample_rate = RATE
    vad = sherpa_onnx.VoiceActivityDetector(config, buffer_size_in_seconds=60)
    window = config.silero_vad.window_size
    padded = np.pad(samples, (0, window - len(samples) % window))
    for offset in range(0, len(padded), window):
        vad.accept_waveform(padded[offset:offset + window])
    vad.flush()
    parts = []
    while not vad.empty():
        parts.append(np.asarray(vad.front.samples, dtype=np.float32))
        vad.pop()
    return parts
