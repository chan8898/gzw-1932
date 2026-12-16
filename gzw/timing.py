"""Frame intervals are zero-based, half open. Dissolves overlap the preceding shot."""

import json
from pathlib import Path


def timeline(shots, fps=24):
    if type(fps) is not int or fps <= 0 or not shots:
        raise ValueError("invalid frame rate or empty timeline")
    end = previous_tail = 0
    result = []
    for shot in shots:
        duration = shot["duration_s"] * fps
        overlap = shot["overlap_frames"]
        if (
            type(duration) is not int
            or duration <= 0
            or type(overlap) is not int
            or not 0 <= overlap < duration
            or overlap > previous_tail
        ):
            raise ValueError(f"{shot['id']}: invalid duration or overlap")
        start = end - overlap
        end = start + duration
        previous_tail = duration - overlap
        result.append(
            {"id": shot["id"], "start_frame": start, "end_frame": end, "overlap_frames": overlap}
        )
    return {"fps": fps, "total_frames": end, "duration_s": end / fps, "shots": result}


def write_timeline(data, path=Path("out/timeline.json")):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
