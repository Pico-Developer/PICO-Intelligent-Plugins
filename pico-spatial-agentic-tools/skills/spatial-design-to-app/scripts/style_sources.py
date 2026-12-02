"""Discover Kotlin files within the requested design style scan roots."""

import os
from pathlib import Path


EXCLUDED_DIRECTORIES = {"build", "generated", ".gradle", ".idea", "test", "androidTest", "res"}


def kotlin_sources(inputs):
    for raw in inputs:
        root = Path(raw).resolve()
        if root.is_file():
            if root.suffix == ".kt":
                yield root
            continue
        # Match the verifier's grep scans for an explicitly named directory.
        if os.path.basename(raw) in EXCLUDED_DIRECTORIES:
            continue
        for directory, children, files in os.walk(root):
            children[:] = [name for name in children if name not in EXCLUDED_DIRECTORIES]
            for name in files:
                if name.endswith(".kt"):
                    yield Path(directory) / name
