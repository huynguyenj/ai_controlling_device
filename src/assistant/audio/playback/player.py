"""Phát âm thanh ra loa mặc định của Windows."""

import numpy as np
import numpy.typing as npt
import sounddevice as sd

from assistant.core.diagnostics.errors import AudioDeviceError


def play_audio(audio_samples: npt.NDArray[np.float32], sample_rate_hz: int) -> None:
    """Phát một đoạn âm thanh, đợi phát xong mới trả về.

    Args:
        audio_samples: Mảng một chiều, mỗi mẫu nằm trong khoảng -1.0 tới 1.0.
        sample_rate_hz: Số mẫu mỗi giây. Sai số này làm âm thanh bị tăng tốc hoặc giảm tốc.

    Raises:
        AudioDeviceError: Không mở được loa.
    """
    try:
        sd.play(audio_samples, samplerate=sample_rate_hz, blocking=True)
    except sd.PortAudioError as error:
        raise AudioDeviceError(f"Không phát được âm thanh ra loa: {error}") from error
