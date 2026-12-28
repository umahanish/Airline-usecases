# One image for every platform service; Compose and Kubernetes pick the service with the command.
#   docker build -t airline-ai:local .                    (laptop: local and offline providers)
#   docker build --build-arg CLOUD=1 -t airline-ai:cloud . (adds the Claude cloud clients)
FROM python:3.12-slim

ARG CLOUD=0
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 DATA_DIR=/data

WORKDIR /app
COPY requirements.txt requirements-cloud.txt ./
RUN pip install --no-compile --only-binary :all: -r requirements.txt \
 && if [ "$CLOUD" = "1" ]; then pip install --no-compile --only-binary :all: -r requirements-cloud.txt; fi

COPY airline_ai/ airline_ai/
COPY knowledge/ knowledge/
COPY smoke_test.py ./

# A fixed, unprivileged user; Kubernetes also runs it with a read-only root filesystem.
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app \
 && mkdir -p /data && chown 10001:10001 /data
USER 10001

CMD ["python", "-m", "airline_ai.gateway"]
