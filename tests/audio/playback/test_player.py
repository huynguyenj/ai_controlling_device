"""Test phát âm thanh, không dùng loa thật."""

import numpy as np
import pytest
import sounddevice as sd

from assistant.audio.playback.player import play_audio
from assistant.core.diagnostics.errors import AudioDeviceError


def test_unavailable_speaker_raises_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail_to_play(*_arguments: object, **_options: object) -> None:
        raise sd.PortAudioError("Device unavailable")

    monkeypatch.setattr(sd, "play", fail_to_play)

    with pytest.raises(AudioDeviceError, match="Không phát được âm thanh"):
        play_audio(np.zeros(160, dtype=np.float32), sample_rate_hz=16_000)
