"""Single configured Skyfield loader.

Skyfield's module-level `load` resolves relative to the *current working
directory*, so a process started from a different directory silently re-downloads
~17MB of ephemeris data on first use. That would hang the
first request after every cold start.

Everything therefore goes through `loader()` here, pointed at `SKYFIELD_DATA`
(set by the Dockerfile to the directory the data was baked into).
"""

from __future__ import annotations

import os
from functools import lru_cache

from skyfield.api import Loader

DEFAULT_DATA_DIR = os.environ.get("SKYFIELD_DATA", ".")

# The planetary ephemeris. DE421 is compact (17MB) and amply accurate for
# geocentric planetary longitudes over the range birth charts need.
EPHEMERIS_FILE = "de421.bsp"


@lru_cache(maxsize=1)
def loader() -> Loader:
    directory = os.environ.get("SKYFIELD_DATA", DEFAULT_DATA_DIR)
    os.makedirs(directory, exist_ok=True)
    return Loader(directory)


@lru_cache(maxsize=1)
def ephemeris():
    return loader()(EPHEMERIS_FILE)


@lru_cache(maxsize=1)
def timescale():
    return loader().timescale()
