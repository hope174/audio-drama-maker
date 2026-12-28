"""Where things live in the audio dramas folder."""

import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    # Built as Film Maker.exe: films and sounds sit next to the program,
    # and the engine's own files are unpacked beside its code.
    ROOT = Path(sys.executable).resolve().parent
    ENGINE_DIR = Path(sys._MEIPASS) / "dramaengine"
else:
    ROOT = Path(__file__).resolve().parent.parent
    ENGINE_DIR = ROOT / "dramaengine"
FILMS_DIR = ROOT / "my dramas"
for _old_name in ("audio dramas", "films"):   # what it was called before
    if not FILMS_DIR.exists() and (ROOT / _old_name).exists():
        FILMS_DIR = ROOT / _old_name
NOTES_DIR = ROOT / "drama notes"
if not NOTES_DIR.exists() and (FILMS_DIR / "drama notes").exists():
    NOTES_DIR = FILMS_DIR / "drama notes"   # where it was before
SHARED_SOUNDS_DIR = ROOT / "sounds"
SOUND_FOLDERS_FILE = ROOT / "sound-folders.txt"
EARS_FILE = ROOT / "ears.txt"   # the head chosen on this computer, made by the ears command
CACHE_DIR = ROOT / ".cache"
TTS_CACHE_DIR = CACHE_DIR / "speech"
GAINS_FILE = CACHE_DIR / "drama-gains.json"
TEMPLATE = ENGINE_DIR / "template_script.txt"
