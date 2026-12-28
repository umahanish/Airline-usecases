# One image for every platform service; Compose and Kubernetes pick the service with the command.
#   docker build -t airline-ai:local .                    (laptop: local and offline providers)
#   docker build --build-arg CLOUD=1 -t airline-ai:cloud . (adds the Claude cloud clients)
FROM python:3.12-slim

ARG CLOUD=0
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 DATA_DIR=/data

WORKDIR /app
# The lock files pin every package, dependencies included, with hashes; pip refuses anything else.
COPY requirements.lock requirements-cloud.lock ./
RUN if [ "$CLOUD" = "1" ]; then lock=requirements-cloud.lock; else lock=requirements.lock; fi \
 && pip install --no-compile --only-binary :all: --require-hashes --no-deps -r "$lock"

COPY airline_ai/ airline_ai/
COPY knowledge/ knowledge/
COPY smoke_test.py ./

# A fixed, unprivileged user; Kubernetes also runs it with a read-only root filesystem.
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app \
 && mkdir -p /data && chown 10001:10001 /data
USER 10001

CMD ["python", "-m", "airline_ai.gateway"]
