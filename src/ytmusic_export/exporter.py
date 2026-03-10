"""Write M3U playlist files from fetched playlist data."""

from pathlib import Path

from ytmusic_export.playlist import Playlist, Track


_UNKNOWN_DURATION = -1


def export_m3u(playlist: Playlist, output: Path) -> int:
    """Write *playlist* to *output* as an extended M3U file.

    Returns the number of tracks written.
    """
    output.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = ["#EXTM3U", f"#PLAYLIST:{playlist.title}", ""]

    for track in playlist.tracks:
        lines.append(_extinf(track))
        lines.append(track.url)
        lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8")
    return len(playlist.tracks)


def _extinf(track: Track) -> str:
    duration = track.duration_seconds if track.duration_seconds is not None else _UNKNOWN_DURATION
    display = f"{track.artist_str} - {track.title}" if track.artists else track.title
    return f"#EXTINF:{duration},{display}"
