"""A Kokoro voice: its name says its language (a = American, b = British) and gender."""

from dataclasses import dataclass

ENGLISH_VOICES = frozenset("""
    af_alloy af_aoede af_bella af_heart af_jessica af_kore af_nicole af_nova af_river af_sarah af_sky
    am_adam am_echo am_eric am_fenrir am_liam am_michael am_onyx am_puck am_santa
    bf_alice bf_emma bf_isabella bf_lily
    bm_daniel bm_fable bm_george bm_lewis
""".split())


@dataclass(frozen=True)
class Voice:
    name: str

    def __post_init__(self) -> None:
        if self.name not in ENGLISH_VOICES:
            raise ValueError(f"{self.name!r} is not an English Kokoro voice, such as af_heart or bf_emma")

    @property
    def language_code(self) -> str:
        return self.name[0]


@dataclass(frozen=True)
class SpeakingStyle:
    """How a reply is spoken: the voice, and its speed as a multiple of Kokoro's normal pace."""

    voice: Voice
    speed: float

    def __post_init__(self) -> None:
        if type(self.speed) not in (int, float) or not 0.5 <= self.speed <= 2.0:
            raise ValueError(f"{self.speed!r} is not a speed from 0.5 to 2.0")
