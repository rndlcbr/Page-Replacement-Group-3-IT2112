"""
Core Page Replacement simulation logic (FIFO, LRU, Optimal) and input parsing.
"""

from dataclasses import dataclass


@dataclass
class Step:
    number: int
    page: int
    frames: list
    result: str
    action: str


def parse_reference_string(raw):
    """Accept comma- or whitespace-separated non-negative page numbers."""
    parts = raw.replace(",", " ").split()
    if not parts:
        raise ValueError("Enter a page-reference string first.")
    try:
        pages = [int(part) for part in parts]
    except ValueError:
        raise ValueError("Page references must be whole numbers separated by commas or spaces.")
    if any(page < 0 for page in pages):
        raise ValueError("Page references must be zero or greater.")
    return pages


def simulate(pages, frame_count, algorithm):
    """Return a frame-by-frame trace and summary metrics for FIFO, LRU, or Optimal."""
    frames = []
    trace = []
    fifo_queue = []
    last_used = {}

    for index, page in enumerate(pages):
        if page in frames:
            result = "HIT"
            action = "Page already in memory"
            last_used[page] = index
        else:
            result = "FAULT"
            if len(frames) < frame_count:
                frames.append(page)
                action = f"Page Fault – Load {page}"
                fifo_queue.append(page)
            else:
                if algorithm == "FIFO":
                    victim = fifo_queue.pop(0)
                    slot = frames.index(victim)
                    frames[slot] = page
                    fifo_queue.append(page)
                    action = f"Page Fault – Replace {victim} (FIFO)"
                elif algorithm == "LRU":
                    victim = min(frames, key=lambda item: last_used.get(item, -1))
                    slot = frames.index(victim)
                    frames[slot] = page
                    action = f"Page Fault – Replace {victim} (LRU)"
                else:  # Optimal
                    future = pages[index + 1:]
                    distances = {}
                    for resident in frames:
                        try:
                            distances[resident] = future.index(resident)
                        except ValueError:
                            distances[resident] = float("inf")
                    victim = max(frames, key=lambda item: distances[item])
                    slot = frames.index(victim)
                    frames[slot] = page
                    action = f"Page Fault – Replace {victim} (Optimal)"
            last_used[page] = index

        trace.append(Step(index + 1, page, frames.copy(), result, action))

    hits = sum(step.result == "HIT" for step in trace)
    faults = len(trace) - hits
    total = len(trace)
    final_frames = frames.copy()

    return (
        trace,
        hits,
        faults,
        (hits / total * 100 if total else 0),
        (faults / total * 100 if total else 0),
        final_frames,
    )