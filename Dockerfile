ARG DOCKER_REGISTRY=docker.io

FROM ${DOCKER_REGISTRY}/python:3.14-slim-trixie AS base

WORKDIR /app

ENV LANG=ru_RU.UTF-8 \
    LC_ALL=ru_RU.UTF-8 \
    PYTHONPATH=/app/ \
    PYTHONUNBUFFERED=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc python3-dev libpq-dev locales \
 && sed -i '/ru_RU.UTF-8/s/^# //g; /en_US.UTF-8/s/^# //g' /etc/locale.gen \
 && locale-gen ru_RU.UTF-8 \
 && apt-get autoclean \
 && apt-get autoremove --yes \
 && rm -rf /var/lib/apt/lists/*


FROM base AS build

COPY --from=ghcr.io/astral-sh/uv:0.9.5 /uv /bin/

COPY pyproject.toml uv.lock ./

RUN uv export --format requirements-txt > ./requirements.txt \
 && pip3 install -r ./requirements.txt


FROM base

COPY --from=build /usr/local /usr/local
COPY src/ alembic.ini ./

CMD ["python", "-m", "presentation.api"]
