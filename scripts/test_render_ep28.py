"""VM test render for WhisperTail ep28 (Flight 19).

Same method as ep26/ep27: fake word-timed SRT built from the script
(word-position estimate across the real voiceover duration), ASS built
by inlining main.py's create_ass_subtitles verbatim (the VM has no
openai/google packages, so main.py cannot be imported). make_ep28.py
is imported with a stubbed `openai` module.

Cue times are word-proportional: each of the 143 words gets
duration/143 seconds. Cue text mimics Whisper output (numbers as
digits: "5", "14", "1945", "2", "6:20", "13", "3", "6", "27", "306").
No anchor contains a number, a number word, a person's name, "Fort
Lauderdale" or "Avengers", so all 7 boundaries should match cleanly
in both the fake SRT and the real Whisper SRT in Replit.
"""
import re
import sys
import textwrap
import types
from pathlib import Path

# --- Stub `openai` (make_ep28 imports it at module level; the VM lacks it) ---
openai_stub = types.ModuleType("openai")


class _DummyOpenAI:
    def __init__(self, *a, **k):
        raise RuntimeError("openai is stubbed in the VM test; no API calls")


class _DummyError(Exception):
    pass


openai_stub.OpenAI = _DummyOpenAI
openai_stub.OpenAIError = _DummyError
sys.modules["openai"] = openai_stub

sys.path.insert(0, "/home/hatch/workspace/whispertail-replit")
import make_ep28  # noqa: E402

WORKDIR = Path("/home/hatch/workspace/whispertail-replit/ep28-test/work")
AUDIO = Path("/home/hatch/workspace/your_files/Flight19_Adam_full_2026-11-30.mp3")
IMAGES_DIR = Path("/home/hatch/workspace/whispertail-replit/ep28-images")

# (sentence text, word count) — final narration, single Adam take,
# 59.72s. Cue text mimics Whisper (numbers as digits: "5", "14",
# "1945", "2", "6:20", "13", "3", "6", "27", "306").
SENTENCES = [
    ("5 bombers. 14 men. 1 afternoon \u2014 and then, nothing.", 9),
    ("December 5th, 1945. 5 Navy Avengers take off from Fort Lauderdale, on a routine training flight.", 16),
    ("2 hours in, the flight leader radios: \"I don't know where we are. We must have got lost after that last turn.\" His compasses failed.", 25),
    ("The planes fly on \u2014 in the wrong direction, over open sea. Their calls grow fainter.", 15),
    ("At 6:20 PM, a last message: prepare to ditch when the fuel runs out. Then silence.", 16),
    ("A rescue plane takes off with 13 men aboard. 3 minutes later, it radios in \u2014 and vanishes.", 17),
    ("6 planes. 27 men. The biggest search yet finds nothing. No wreckage. No bodies.", 14),
    ("So pick a side \u2014 A: they ran out of fuel and ditched at sea.", 14),
    ("B: something else took them.", 5),
    ("Vote below, and follow \u2014 tomorrow: a Navy ship with 306 men vanishes.", 12),
]


def build_cues(audio_duration):
    """Word-proportional sentence cues across the voiceover."""
    total_words = sum(w for _, w in SENTENCES)
    assert total_words == 143, f"word count drift: {total_words}"
    per_word = audio_duration / total_words
    cues = []
    done = 0
    for text, words in SENTENCES:
        start = done * per_word
        done += words
        end = done * per_word
        cues.append((round(start, 2), round(end, 2), text))
    cues[-1] = (cues[-1][0], round(audio_duration, 2), cues[-1][2])
    return cues


def srt_ts(seconds):
    ms = int(round(seconds * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def build_fake_srt(path, cues):
    blocks = []
    for i, (start, end, text) in enumerate(cues, start=1):
        blocks.append(f"{i}\n{srt_ts(start)} --> {srt_ts(end)}\n{text}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")
    return path


# --- Inline main.py's subtitle helpers verbatim (VM cannot import main.py) ---
SRT_TIMESTAMP_LINE = re.compile(
    r"^\d{2}:\d{2}:\d{2}[,.]\d{3}\s+-->\s+"
    r"\d{2}:\d{2}:\d{2}[,.]\d{3}$"
)


def srt_timestamp_to_ass(timestamp):
    match = re.fullmatch(
        r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})",
        timestamp,
    )
    if not match:
        raise RuntimeError("Whisper returned an invalid subtitle timestamp.")
    hours, minutes, seconds, milliseconds = map(int, match.groups())
    total_centiseconds = (
        ((hours * 60 + minutes) * 60 + seconds) * 100 + milliseconds // 10
    )
    hours, remainder = divmod(total_centiseconds, 360000)
    minutes, remainder = divmod(remainder, 6000)
    seconds, centiseconds = divmod(remainder, 100)
    return f"{hours}:{minutes:02}:{seconds:02}.{centiseconds:02}"


def create_ass_subtitles(srt_path, ass_path):
    srt_text = Path(srt_path).read_text(encoding="utf-8")
    blocks = re.split(r"\r?\n\s*\r?\n", srt_text.strip())
    dialogue_lines = []
    for block in blocks:
        lines = [line.strip() for line in block.splitlines()]
        if (
            len(lines) < 3
            or not lines[0].isdigit()
            or not SRT_TIMESTAMP_LINE.fullmatch(lines[1])
        ):
            raise RuntimeError("Cannot convert an invalid SRT subtitle block.")
        start, end = (timestamp.strip() for timestamp in lines[1].split("-->"))
        caption = " ".join(lines[2:]).strip()
        if not caption:
            continue
        wrapped_lines = textwrap.wrap(
            caption,
            width=36,
            break_long_words=True,
            break_on_hyphens=False,
        )
        ass_text = r"\N".join(
            line.replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}")
            for line in wrapped_lines
        )
        dialogue_lines.append(
            "Dialogue: 0,"
            f"{srt_timestamp_to_ass(start)},"
            f"{srt_timestamp_to_ass(end)},"
            f"Default,,0,0,0,,{ass_text}"
        )
    if not dialogue_lines:
        raise RuntimeError("No valid subtitles were available for the video.")
    ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,48,&H0000FFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,5,72,72,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass_path = Path(ass_path)
    ass_path.parent.mkdir(parents=True, exist_ok=True)
    ass_path.write_text(
        ass_header + "\n".join(dialogue_lines) + "\n",
        encoding="utf-8",
    )
    return ass_path


def main():
    WORKDIR.mkdir(parents=True, exist_ok=True)
    audio_duration = make_ep28.get_audio_duration(AUDIO)
    print(f"Voiceover duration: {audio_duration:.2f}s")
    cues = build_cues(audio_duration)
    print(f"Fake SRT: {len(cues)} sentence cues")
    for start, end, text in cues:
        print(f"  [{start:6.2f}-{end:6.2f}] {text[:60]}")
    srt_path = build_fake_srt(WORKDIR / "voiceover.srt", cues)
    ass_path = create_ass_subtitles(srt_path, WORKDIR / "voiceover.ass")
    n_dialogue = sum(
        1
        for line in Path(ass_path).read_text(encoding="utf-8").splitlines()
        if line.startswith("Dialogue:")
    )
    print(f"ASS subtitle cues: {n_dialogue}")
    beat_boundaries = make_ep28.compute_beat_boundaries(str(srt_path), audio_duration)
    for i, (start, end) in enumerate(beat_boundaries):
        print(f"  Beat {i + 1}: {start:.2f}s - {end:.2f}s ({end - start:.2f}s)")
    beat_images = [IMAGES_DIR / f for f in make_ep28.IMAGE_FILENAMES]
    beat_images.append(None)
    video_path = make_ep28.render_ep28_video(
        beat_images,
        AUDIO,
        ass_path,
        WORKDIR / "final_video_test.mp4",
        beat_boundaries,
        audio_duration,
        WORKDIR,
    )
    print(f"TEST RENDER DONE: {video_path} ({video_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
