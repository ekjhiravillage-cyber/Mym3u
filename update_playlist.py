import urllib.request
from pathlib import Path

SOURCE_URL = "https://prtstream.vercel.app/api/prt"
OUTPUT_FILE = Path("playlist.m3u")


def fetch_playlist(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (PRTStream-M3U-Updater)",
            "Accept": "*/*",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        raw_bytes = response.read()
    return raw_bytes.decode("utf-8", errors="replace")


def build_new_playlist(source_text: str) -> str:
    lines = [line.strip() for line in source_text.splitlines() if line.strip()]
    if not lines:
        raise ValueError("Source playlist empty hai.")

    if not lines[0].startswith("#EXTM3U"):
        lines.insert(0, "#EXTM3U")

    return "\n".join(lines) + "\n"


def main() -> None:
    source_text = fetch_playlist(SOURCE_URL)
    new_content = build_new_playlist(source_text)

    old_content = OUTPUT_FILE.read_text(encoding="utf-8") if OUTPUT_FILE.exists() else ""
    if new_content == old_content:
        print("Playlist me koi change nahi hai. Commit skip kiya gaya.")
        return

    OUTPUT_FILE.write_text(new_content, encoding="utf-8")
    print(f"Nayi playlist save ho gayi: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
