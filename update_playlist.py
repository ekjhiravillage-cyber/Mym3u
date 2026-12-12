import time
import urllib.error
import urllib.request
from pathlib import Path

SOURCE_URL = "https://prtstream.vercel.app/api/prt"
OUTPUT_FILE = Path("playlist.m3u")
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 5


def fetch_playlist(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (PRTStream-M3U-Updater)",
            "Accept": "*/*",
        },
    )

    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                raw_bytes = response.read()
            return raw_bytes.decode("utf-8", errors="replace")
        except urllib.error.HTTPError as err:
            last_error = err
            print(f"Attempt {attempt}/{MAX_RETRIES}: HTTP {err.code} ({err.reason})")
            if err.code >= 500 or err.code == 429:
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY_SECONDS * attempt)
                continue
            raise
        except urllib.error.URLError as err:
            last_error = err
            print(f"Attempt {attempt}/{MAX_RETRIES}: Network error - {err.reason}")
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY_SECONDS * attempt)
            continue

    raise RuntimeError(f"Source fetch fail hua {MAX_RETRIES} attempts ke baad: {last_error}")


def build_new_playlist(source_text: str) -> str:
    lines = [line.strip() for line in source_text.splitlines() if line.strip()]
    if not lines:
        raise ValueError("Source playlist empty hai.")

    if not lines[0].startswith("#EXTM3U"):
        lines.insert(0, "#EXTM3U")

    return "\n".join(lines) + "\n"


def main() -> None:
    try:
        source_text = fetch_playlist(SOURCE_URL)
    except RuntimeError as err:
        # Agar source API 500 error de rahi hai to purani playlist bachayein aur job ko cleanly skip karein
        print(f"Warning: {err}. Purani playlist barkarar rakhi gayi.")
        return

    new_content = build_new_playlist(source_text)

    old_content = OUTPUT_FILE.read_text(encoding="utf-8") if OUTPUT_FILE.exists() else ""
    if new_content == old_content:
        print("Playlist me koi change nahi hai. Commit skip kiya gaya.")
        return

    OUTPUT_FILE.write_text(new_content, encoding="utf-8")
    print(f"Nayi playlist save ho gayi: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
