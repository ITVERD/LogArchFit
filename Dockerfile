ARG PYTHON_IMAGE=python:3.13-alpine@sha256:2dafa4c95926379dcc636436837cce19e084c7c42cf65f141e011529febca06e
FROM ${PYTHON_IMAGE} AS builder
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build
RUN apk upgrade --no-cache && apk add --no-cache build-base
COPY requirements-container.txt .
RUN python -m pip wheel --no-cache-dir --require-hashes --no-deps --wheel-dir /wheels \
    --no-binary=lz4 --only-binary=zstandard -r requirements-container.txt
COPY pyproject.toml README.md LICENSE NOTICE THIRD_PARTY_NOTICES.md ./
COPY src/ src/
COPY third_party_licenses/ third_party_licenses/
ARG SOURCE_DATE_EPOCH=1798761600
RUN python -m pip wheel --no-cache-dir --no-deps --wheel-dir /wheels .

FROM builder AS runtime-tree
COPY scripts/assemble-runtime.sh /build/assemble-runtime.sh
RUN sh /build/assemble-runtime.sh
COPY runtime_licenses/ /runtime/usr/share/licenses/logarchfit-runtime/
RUN --network=none python -m pip install --no-cache-dir --no-index --find-links=/wheels \
    --root=/runtime --no-compile 'logarchfit[codecs]==0.1.0'

FROM scratch
ARG SOURCE_REVISION
LABEL org.opencontainers.image.title="LogArchFit by ITVERD" \
      org.opencontainers.image.description="Local log archive benchmark and decision engine" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.version="0.1.0" \
      org.opencontainers.image.revision="${SOURCE_REVISION}"
COPY --from=runtime-tree /runtime/ /
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER 65532:65532
WORKDIR /data
ENTRYPOINT ["/usr/local/bin/python3.13", "-B", "-m", "logarchfit"]
CMD ["--help"]
