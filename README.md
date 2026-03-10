# youtube-music-playlist-export

Export your YouTube Music playlists to M3U playlist files.

## Overview

This tool fetches playlists from YouTube Music and saves them as `.m3u` files, making it easy to use your playlists in local media players (VLC, foobar2000, etc.) or other services that support the M3U format.

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) for package management

## Installation

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone https://github.com/2gn/youtube-music-playlist-export.git
cd youtube-music-playlist-export

# Install dependencies
uv sync
```

## Usage

### Authenticate (required for private playlists / liked songs)

```bash
uv run ytmusic-export auth
```

This opens a browser window for OAuth sign-in and saves credentials to
`~/.config/ytmusic-export/oauth.json`. Public playlists work without authentication.

### Export a playlist

```bash
# Export to a file named after the playlist title
uv run ytmusic-export export PLxxxxxxxxxxxxxxxxxxxxxxxxxx

# Export to a specific file
uv run ytmusic-export export PLxxxxxxxxxxxxxxxxxxxxxxxxxx -o my-playlist.m3u

# Export liked songs (requires auth)
uv run ytmusic-export export LM -o liked.m3u
```

The playlist ID is the part of the YouTube Music URL after `list=`, e.g.:
`https://music.youtube.com/playlist?list=PLxxxxxxxxxxxxxxxxxxxxxxxxxx`

### Options

```
export [OPTIONS] PLAYLIST_ID

  --output, -o  PATH    Output .m3u file path (default: <playlist_title>.m3u)
  --auth        PATH    Path to OAuth credentials file
```

## Output Format

Exported files are extended M3U playlists (UTF-8) with `#EXTINF` metadata lines
and `https://music.youtube.com/watch?v=…` URLs for each track:

```m3u
#EXTM3U
#PLAYLIST:My Playlist

#EXTINF:214,Artist Name - Track Title
https://music.youtube.com/watch?v=xxxxxxxxxxx

#EXTINF:183,Another Artist - Another Track
https://music.youtube.com/watch?v=yyyyyyyyyyy
```

## License

MIT
