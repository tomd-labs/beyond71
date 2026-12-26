# Beyond71 OCI container (GitHub Packages)

The public Beyond71 source is packaged as a minimal non-root OCI image with no runtime dependencies beyond Python's standard library. The package consists of the simulator, its license, README and release metadata. It does not include personal data, credentials, model keys or build caches.

Package location: [Beyond71 in GitHub Packages](https://github.com/users/tomd-labs/packages/container/package/beyond71).

After the package is published and its access permits downloading:

```sh
docker pull ghcr.io/tomd-labs/beyond71:0.4.0
docker run --rm --network none ghcr.io/tomd-labs/beyond71:0.4.0 --help
docker run --rm --network none ghcr.io/tomd-labs/beyond71:0.4.0 --steps 71 --trials 100 --seed 71
```

A report can be written into a mounted writable directory. The image runs as UID/GID 10001 by default; grant that identity write access to the mounted directory or use your own non-root UID/GID if appropriate.

```sh
mkdir -p reports
docker run --rm --network none --user "$(id -u):$(id -g)" \
  -v "$(pwd)/reports:/output" ghcr.io/tomd-labs/beyond71:0.4.0 \
  --steps 71 --trials 100 --seed 71 --output /output/results.json
```

Build locally from an exact source commit:

```sh
docker build --build-arg VERSION=0.4.0 --build-arg REVISION="$(git rev-parse HEAD)" -t beyond71:0.4.0 .
docker run --rm --network none beyond71:0.4.0 --steps 20 --trials 3 --seed 71
```

The package workflow publishes the project version and a full commit-SHA tag. Pin the immutable published manifest digest for exact image reproduction; the Dockerfile's explicit base release tag can receive upstream rebuilding, so rebuilding from source need not be byte-identical. Fixed seeds and input options reproduce the simulated experiment. This image does not run or benchmark ChatGPT, Claude or Gemini live; it runs public Beyond71 synthetic decision-policy research. See [the lab](https://tomdlabs.com/research/beyond71/) for context.

Release automation uses the repository-scoped GitHub Actions token with read-only source access and package-write permission. It runs source tests, builds the image and runs offline CLI smoke tests before pushing. The linked registry package visibility is managed separately by GitHub.
