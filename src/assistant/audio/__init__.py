"""Thu âm từ micro và phát âm thanh ra loa."""

from assistant.audio.playback.player import play_audio
from assistant.audio.recording.microphone import (
    SAMPLE_RATE_HZ,
    Microphone,
    list_microphones,
    record_audio,
    select_microphone,
)

__all__ = [
    "SAMPLE_RATE_HZ",
    "Microphone",
    "list_microphones",
    "play_audio",
    "record_audio",
    "select_microphone",
]
