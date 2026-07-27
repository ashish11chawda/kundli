# Ephemeris and star-catalogue data are fetched at BUILD time, never at runtime.
# Skyfield otherwise downloads ~17MB on first use, which would hang the first
# request after every cold start.
FROM python:3.12-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    SKYFIELD_DATA=/opt/skyfield

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY jyotish ./jyotish
COPY static ./static
COPY app.py .

# Pre-fetch de421.bsp (17MB) and hip_main.dat (51MB, needed for Spica -> ayanamsa)
# into SKYFIELD_DATA, going through the same loader the app uses so the runtime
# looks in exactly the directory we filled. Without this the first request after
# a cold start blocks on a 68MB download.
RUN python -c "\
from jyotish.ephemeris import ephemeris, hipparcos_dataframe; \
ephemeris(); hipparcos_dataframe(); \
print('ephemeris cached')"

# Fail the build rather than ship an image that would download at runtime.
RUN test -f $SKYFIELD_DATA/de421.bsp && test -f $SKYFIELD_DATA/hip_main.dat

EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
