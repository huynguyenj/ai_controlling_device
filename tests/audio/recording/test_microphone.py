"""Test chọn micro và thu âm, không dùng micro thật."""

import numpy as np
import pytest
import sounddevice as sd

from assistant.audio.recording.microphone import Microphone, record_audio, select_microphone
from assistant.core.diagnostics.errors import AudioDeviceError

DEFAULT_MICROPHONE = Microphone(index=6, name="Primary Sound Capture Driver")
HEADSET_MICROPHONE = Microphone(index=7, name="Microphone (C-Media(R) Audio)")
WEBCAM_MICROPHONE = Microphone(index=8, name="Microphone (Webcam)")
MICROPHONES = [DEFAULT_MICROPHONE, HEADSET_MICROPHONE, WEBCAM_MICROPHONE]


@pytest.mark.parametrize(
    ("wanted_name", "expected"),
    [("", DEFAULT_MICROPHONE), ("c-media", HEADSET_MICROPHONE), ("Webcam", WEBCAM_MICROPHONE)],
)
def test_matching_name_returns_microphone(wanted_name: str, expected: Microphone) -> None:
    assert select_microphone(wanted_name, MICROPHONES) == expected


@pytest.mark.parametrize(
    ("wanted_name", "expected_message"),
    [("Blue Yeti", "không khớp với micro nào"), ("Microphone", "khớp với nhiều micro")],
)
def test_unclear_name_raises_error(wanted_name: str, expected_message: str) -> None:
    with pytest.raises(AudioDeviceError, match=expected_message):
        select_microphone(wanted_name, MICROPHONES)


def test_no_microphone_raises_error() -> None:
    with pytest.raises(AudioDeviceError, match="Không tìm thấy micro nào"):
        select_microphone("", [])


def test_recording_is_one_dimensional_16_khz_mono(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_rec(
        frames: int, samplerate: int, channels: int, device: int, **_options: object
    ) -> np.ndarray:
        assert (samplerate, channels, device) == (16_000, 1, HEADSET_MICROPHONE.index)
        return np.zeros((frames, channels), dtype=np.float32)

    monkeypatch.setattr(sd, "rec", fake_rec)

    assert record_audio(HEADSET_MICROPHONE, duration_seconds=0.5).shape == (8_000,)


def test_unavailable_microphone_raises_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail_to_record(**_options: object) -> None:
        raise sd.PortAudioError("Device unavailable")

    monkeypatch.setattr(sd, "rec", fail_to_record)

    with pytest.raises(AudioDeviceError, match="Device unavailable"):
        record_audio(HEADSET_MICROPHONE, duration_seconds=1)
