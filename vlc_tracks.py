"""Read the elementary streams of a libVLC 3 media.

python-vlc declares the audio, video and subtitle pointers of
libvlc_media_track_t as three fields, but in C they share one (a union). Reading
a track through its bindings therefore dereferences garbage and crashes the
whole app, so the structure is declared here instead.
"""
import ctypes

_KINDS = {0: "audio", 1: "video", 2: "text"}


class _Audio(ctypes.Structure):
    _fields_ = [("channels", ctypes.c_uint), ("rate", ctypes.c_uint)]


class _Video(ctypes.Structure):
    # The C structure goes on; only this unchanged beginning is read.
    _fields_ = [("height", ctypes.c_uint), ("width", ctypes.c_uint),
                ("sar_num", ctypes.c_uint), ("sar_den", ctypes.c_uint),
                ("fps_num", ctypes.c_uint), ("fps_den", ctypes.c_uint)]


class _Track(ctypes.Structure):
    _fields_ = [("codec", ctypes.c_uint32), ("original_fourcc", ctypes.c_uint32),
                ("id", ctypes.c_int), ("type", ctypes.c_int),
                ("profile", ctypes.c_int), ("level", ctypes.c_int),
                ("details", ctypes.c_void_p), ("bitrate", ctypes.c_uint),
                ("language", ctypes.c_char_p), ("description", ctypes.c_char_p)]


def read_tracks(vlc, media):
    """``(kind, codec name, values)`` for each stream libVLC has found so far."""
    rows = ctypes.POINTER(ctypes.POINTER(_Track))()
    read = vlc.dll.libvlc_media_tracks_get
    read.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    read.restype = ctypes.c_uint
    count = read(media, ctypes.byref(rows))
    result = []
    try:
        for index in range(count):
            track = rows[index].contents
            kind = _KINDS.get(track.type)
            if kind is None:
                continue
            values = {"language": (track.language or b"").decode("utf-8", "replace")}
            if track.details and kind == "audio":
                audio = ctypes.cast(track.details, ctypes.POINTER(_Audio)).contents
                values.update(channels=audio.channels, rate=audio.rate)
            elif track.details and kind == "video":
                video = ctypes.cast(track.details, ctypes.POINTER(_Video)).contents
                values.update(width=video.width, height=video.height,
                              fps=round(video.fps_num / video.fps_den, 3) if video.fps_den else 0)
            describe = vlc.dll.libvlc_media_get_codec_description
            describe.argtypes = [ctypes.c_int, ctypes.c_uint32]
            describe.restype = ctypes.c_char_p
            codec = (describe(track.type, track.codec) or b"").decode("utf-8", "replace")
            result.append((kind, codec, values))
    finally:
        if count:
            release = vlc.dll.libvlc_media_tracks_release
            release.argtypes = [ctypes.c_void_p, ctypes.c_uint]
            release.restype = None
            release(rows, count)
    return result
