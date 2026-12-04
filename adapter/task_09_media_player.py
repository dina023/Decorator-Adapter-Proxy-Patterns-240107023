from abc import ABC, abstractmethod


class AudioPlayer(ABC):
    @abstractmethod
    def play(self, file_name: str) -> None:
        pass


class AdvancedCodecLibrary:
    def decode_flac(self, path: str) -> None:
        print(f"[AdvancedCodec] Decoding FLAC stream from '{path}'")

    def decode_ogg(self, path: str) -> None:
        print(f"[AdvancedCodec] Decoding OGG Vorbis stream from '{path}'")


class MediaFormatAdapter(AudioPlayer):
    def __init__(self, codec_library: AdvancedCodecLibrary) -> None:
        self._codec = codec_library

    def play(self, file_name: str) -> None:
        lower = file_name.lower()
        if lower.endswith(".mp3"):
            print(f"[AudioPlayer] Playing native MP3 '{file_name}'")
        elif lower.endswith(".flac"):
            self._codec.decode_flac(file_name)
        elif lower.endswith(".ogg"):
            self._codec.decode_ogg(file_name)
        else:
            raise ValueError(f"Unsupported audio format: {file_name}")


if __name__ == "__main__":
    player: AudioPlayer = MediaFormatAdapter(AdvancedCodecLibrary())
    player.play("song.mp3")
    player.play("album_track.flac")
    player.play("podcast_ep1.ogg")
