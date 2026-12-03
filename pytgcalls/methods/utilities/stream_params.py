from pathlib import Path

from ntgcalls import AudioDescription
from ntgcalls import MediaDescription
from ntgcalls import VideoDescription

from ...media_devices.input_device import InputDevice
from ...media_devices.speaker_device import SpeakerDevice
from ...types import RecordStream
from ...types.raw import AudioStream
from ...types.raw import Stream
from ...types.raw import VideoStream
from ...types.stream.media_stream import MediaStream


class StreamParams:
    @staticmethod
    async def get_stream_params(
        stream: str | Path | InputDevice | Stream | None,
        playback_id: str | None = None,
    ) -> MediaDescription:
        if stream is not None:
            if isinstance(stream, (str, Path, InputDevice)):
                stream = MediaStream(stream)
            if isinstance(stream, MediaStream):
                await stream.check_stream()
            elif isinstance(stream, RecordStream):
                raise ValueError(
                    'Stream should be an instance of '
                    'MediaStream or a raw Stream',
                )

        return StreamParams._parse_stream_description(stream, playback_id)  # type: ignore

    @staticmethod
    def _parse_media_description(
        media: AudioStream | VideoStream | None,
        playback_id: str | None = None,
    ) -> AudioDescription | VideoDescription | None:
        if media is not None:
            if isinstance(media, AudioStream):
                description = AudioDescription(
                    media_source=media.media_source,
                    input=media.path,
                    sample_rate=media.parameters.bitrate,
                    channel_count=media.parameters.channels,
                    keep_open=False,
                )
                description.playback_id = playback_id or ''
                return description
            elif isinstance(media, VideoStream):
                description = VideoDescription(
                    media_source=media.media_source,
                    input=media.path,
                    width=media.parameters.width,
                    height=media.parameters.height,
                    fps=media.parameters.frame_rate,
                    keep_open=False,
                )
                description.playback_id = playback_id or ''
                return description
        return None

    @staticmethod
    def _parse_stream_description(
        stream: Stream | None,
        playback_id: str | None = None,
    ) -> MediaDescription:
        return MediaDescription(
            microphone=StreamParams._parse_media_description(
                None if stream is None else stream.microphone,
                playback_id,
            ),
            speaker=StreamParams._parse_media_description(
                None if stream is None else stream.speaker,
            ),
            camera=StreamParams._parse_media_description(
                None if stream is None else stream.camera,
                playback_id if stream is not None and stream.microphone is None else None,
            ),
            screen=StreamParams._parse_media_description(
                None if stream is None else stream.screen,
                playback_id
                if stream is not None and stream.microphone is None and stream.camera is None
                else None,
            ),
        )

    @staticmethod
    async def get_record_params(
        stream: str | Path | Stream | SpeakerDevice | None,
    ) -> MediaDescription:
        if stream is not None:
            if isinstance(stream, (str, Path, SpeakerDevice)):
                stream = RecordStream(stream)
            if isinstance(stream, MediaStream):
                raise ValueError(
                    'Stream should be an instance of '
                    'RecordStream or a raw Stream',
                )
        return StreamParams._parse_stream_description(stream)  # type: ignore
