"""Chọn micro và thu âm."""

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
import sounddevice as sd

from assistant.core.diagnostics.errors import AudioDeviceError

# Model nhận giọng nói và bộ phát hiện tiếng nói đều cần âm thanh 16 kHz, một kênh.
SAMPLE_RATE_HZ = 16_000

# Windows đưa ra cùng một micro qua nhiều bộ giao tiếp. Chọn DirectSound vì nó tự đổi
# sang 16 kHz (WASAPI và WDM-KS từ chối) và không cắt cụt tên micro như MME.
HOST_API_NAME = "Windows DirectSound"


@dataclass(frozen=True, slots=True)
class Microphone:
    """Một micro trên máy. `index` là số sounddevice dùng,
    có thể đổi khi cắm thiết bị khác."""

    index: int
    name: str


def list_microphones() -> list[Microphone]:
    """Liệt kê micro dùng được. Micro mặc định của Windows đứng đầu danh sách."""
    return [
        Microphone(index=device["index"], name=device["name"])
        for device in sd.query_devices()
        if device["max_input_channels"] > 0
        and sd.query_hostapis(device["hostapi"])["name"] == HOST_API_NAME
    ]


def select_microphone(wanted_name: str, microphones: list[Microphone]) -> Microphone:
    """Chọn micro theo tên trong cấu hình.

    Args:
        wanted_name: Một phần của tên micro, không phân biệt chữ hoa, chữ thường. Chuỗi
            rỗng nghĩa là dùng micro mặc định của Windows.
        microphones: Kết quả của `list_microphones`.

    Raises:
        AudioDeviceError: Không có micro nào, hoặc tên không khớp đúng một micro.
    """
    if not microphones:
        raise AudioDeviceError("Không tìm thấy micro nào trên máy")
    if not wanted_name:
        return microphones[0]
    matches = [mic for mic in microphones if wanted_name.casefold() in mic.name.casefold()]
    if (len(matches)) != 1:
        problem = "khớp với nhiều micro" if matches else "không khớp với micro nào"
        available_names = ", ".join(f"'{mic.name}'" for mic in matches or microphones)
        raise AudioDeviceError(f"Tên micro '{wanted_name}' {problem}. Đang có: {available_names}")
    return matches[0]


def record_audio(microphone: Microphone, duration_seconds: float) -> npt.NDArray[np.float32]:
    """Thu âm trong một khoảng thời gian cố định, đợi thu xong mới trả về.

    Returns:
        Mảng một chiều ở 16 kHz, mỗi mẫu nằm trong khoảng -1.0 tới 1.0.

    Raises:
        AudioDeviceError: Không mở được micro.
    """
    try:
        recording = sd.rec(
            frames=round(duration_seconds * SAMPLE_RATE_HZ),
            samplerate=SAMPLE_RATE_HZ,
            channels=1,
            dtype="float32",
            device=microphone.index,
            blocking=True,
        )
    except sd.PortAudioError as error:
        raise AudioDeviceError(f"Không thu được âm từ '{microphone.name}': {error}") from error
    return recording[:, 0]
