import os
import tempfile
from pathlib import Path

# Revised after critique: the draft explained the delay; this version keeps
# the visual but lands a punchline — the ducks aren't slow, they're in charge.
ENTRY = "Sorry, a duck family crossed the road like they owned it, and I wasn't going to argue with the landlords."
MAX_CHARS = 120


def validate(text):
    if not text.strip():
        raise ValueError("entry must not be blank")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over the {MAX_CHARS} cap")


def resolve_output_dir():
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        out = Path(env_dir)
        out.mkdir(parents=True, exist_ok=True)
        return out
    out = Path("/output")
    try:
        out.mkdir(parents=True, exist_ok=True)
        probe = out / ".write-probe"
        probe.write_text("", encoding="utf-8")
        probe.unlink()
        return out
    except OSError:
        fallback = Path("./output")
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


def write_atomically(out_dir, text):
    fd, tmp_name = tempfile.mkstemp(dir=str(out_dir), prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(tmp_name, out_dir / "entry.txt")
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def main():
    validate(ENTRY)
    out_dir = resolve_output_dir()
    write_atomically(out_dir, ENTRY)
    written = (out_dir / "entry.txt").read_text(encoding="utf-8")
    if written != ENTRY:
        raise RuntimeError("read-back verification failed")
    validate(written)


if __name__ == "__main__":
    main()
