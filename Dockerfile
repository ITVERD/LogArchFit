ARG PYTHON_IMAGE=python:3.13-alpine@sha256:2dafa4c95926379dcc636436837cce19e084c7c42cf65f141e011529febca06e
FROM ${PYTHON_IMAGE} AS builder
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build
RUN apk add --no-cache build-base
COPY requirements-container.txt .
RUN python -m pip wheel --no-cache-dir --require-hashes --no-deps --wheel-dir /wheels \
    --no-binary=lz4 --only-binary=zstandard -r requirements-container.txt
COPY pyproject.toml README.md LICENSE NOTICE THIRD_PARTY_NOTICES.md ./
COPY src/ src/
COPY third_party_licenses/ third_party_licenses/
ARG SOURCE_DATE_EPOCH=1798761600
RUN python -m pip wheel --no-cache-dir --no-deps --wheel-dir /wheels .

FROM ${PYTHON_IMAGE}
LABEL org.opencontainers.image.title="LogArchFit by ITVERD" \
      org.opencontainers.image.description="Local log archive benchmark and decision engine" \
      org.opencontainers.image.licenses="Apache-2.0"
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN apk upgrade --no-cache
RUN --network=none --mount=from=builder,source=/wheels,target=/wheels,readonly \
    python -m pip install --no-cache-dir --no-index --find-links=/wheels 'logarchfit[codecs]==0.1.0rc1'
USER 65532:65532
WORKDIR /data
ENTRYPOINT ["logarchfit"]
CMD ["--help"]
