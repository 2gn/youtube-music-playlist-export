"""Integration test: fetch a real playlist and export it to M3U."""

from pathlib import Path

import pytest

from ytmusic_export.auth import get_client
from ytmusic_export.exporter import export_m3u
from ytmusic_export.playlist import Playlist, Track, fetch_playlist

PLAYLIST_ID = "RDCLAK5uy_n6xsA4G1s9bHFjUyr2MGPBH4LXdj0orZQ"


@pytest.fixture(scope="module")
def playlist() -> Playlist:
    client = get_client()
    return fetch_playlist(client, PLAYLIST_ID)


class TestFetchPlaylist:
    def test_returns_playlist_instance(self, playlist: Playlist) -> None:
        assert isinstance(playlist, Playlist)

    def test_playlist_id_matches(self, playlist: Playlist) -> None:
        assert playlist.id == PLAYLIST_ID

    def test_playlist_has_title(self, playlist: Playlist) -> None:
        assert playlist.title
        assert isinstance(playlist.title, str)

    def test_playlist_has_tracks(self, playlist: Playlist) -> None:
        assert len(playlist.tracks) > 0

    def test_tracks_are_track_instances(self, playlist: Playlist) -> None:
        for track in playlist.tracks:
            assert isinstance(track, Track)

    def test_tracks_have_video_ids(self, playlist: Playlist) -> None:
        for track in playlist.tracks:
            assert track.video_id
            assert isinstance(track.video_id, str)

    def test_tracks_have_titles(self, playlist: Playlist) -> None:
        for track in playlist.tracks:
            assert track.title
            assert isinstance(track.title, str)

    def test_tracks_have_valid_urls(self, playlist: Playlist) -> None:
        for track in playlist.tracks:
            assert track.url.startswith("https://music.youtube.com/watch?v=")
            assert track.video_id in track.url


class TestExportM3U:
    def test_creates_file(self, playlist: Playlist, tmp_path: Path) -> None:
        dest = tmp_path / "playlist.m3u"
        export_m3u(playlist, dest)
        assert dest.exists()

    def test_returns_track_count(self, playlist: Playlist, tmp_path: Path) -> None:
        dest = tmp_path / "playlist.m3u"
        count = export_m3u(playlist, dest)
        assert count == len(playlist.tracks)

    def test_file_is_utf8(self, playlist: Playlist, tmp_path: Path) -> None:
        dest = tmp_path / "playlist.m3u"
        export_m3u(playlist, dest)
        # Should not raise
        dest.read_text(encoding="utf-8")

    def test_starts_with_extm3u_header(self, playlist: Playlist, tmp_path: Path) -> None:
        dest = tmp_path / "playlist.m3u"
        export_m3u(playlist, dest)
        content = dest.read_text(encoding="utf-8")
        assert content.startswith("#EXTM3U")

    def test_contains_playlist_name(self, playlist: Playlist, tmp_path: Path) -> None:
        dest = tmp_path / "playlist.m3u"
        export_m3u(playlist, dest)
        content = dest.read_text(encoding="utf-8")
        assert f"#PLAYLIST:{playlist.title}" in content

    def test_contains_extinf_lines(self, playlist: Playlist, tmp_path: Path) -> None:
        dest = tmp_path / "playlist.m3u"
        export_m3u(playlist, dest)
        content = dest.read_text(encoding="utf-8")
        extinf_count = content.count("#EXTINF:")
        assert extinf_count == len(playlist.tracks)

    def test_contains_all_track_urls(self, playlist: Playlist, tmp_path: Path) -> None:
        dest = tmp_path / "playlist.m3u"
        export_m3u(playlist, dest)
        content = dest.read_text(encoding="utf-8")
        for track in playlist.tracks:
            assert track.url in content

    def test_extinf_format(self, playlist: Playlist, tmp_path: Path) -> None:
        dest = tmp_path / "playlist.m3u"
        export_m3u(playlist, dest)
        lines = dest.read_text(encoding="utf-8").splitlines()
        extinf_lines = [l for l in lines if l.startswith("#EXTINF:")]
        for line in extinf_lines:
            # Must match #EXTINF:<duration>,<display name>
            assert "," in line, f"Missing comma in EXTINF line: {line}"
            duration_part = line.split(",")[0].removeprefix("#EXTINF:")
            assert duration_part.lstrip("-").isdigit(), f"Non-numeric duration: {duration_part}"
