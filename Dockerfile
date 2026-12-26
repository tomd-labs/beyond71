FROM python:3.12.12-slim-bookworm
LABEL org.opencontainers.image.title="Beyond71" \
      org.opencontainers.image.description="Decision-policy research simulator; deterministic synthetic experiments" \
      org.opencontainers.image.source="https://github.com/tomd-labs/beyond71" \
      org.opencontainers.image.licenses="MIT"
ARG VERSION=0.4.0
ARG REVISION=unknown
LABEL org.opencontainers.image.version=$VERSION \
      org.opencontainers.image.revision=$REVISION
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/opt/beyond71
WORKDIR /opt/beyond71
COPY --chown=0:0 project71/ /opt/beyond71/project71/
COPY --chown=0:0 LICENSE README.md pyproject.toml /opt/beyond71/
RUN mkdir /output && chown 10001:10001 /output && chmod 755 /output
USER 10001:10001
WORKDIR /output
ENTRYPOINT ["python", "-m", "project71"]
CMD ["--help"]
