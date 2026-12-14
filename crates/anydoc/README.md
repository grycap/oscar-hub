# AnyDoc Markdown Service

This synchronous OSCAR HTTP service converts binary documents, including PDFs,
to Markdown using `firecrawl-anydoc`. It runs the HTTP server in the container
directly; it has no OSCAR processing script or storage-triggered workflow.

## Synchronous invocation

After deploying `fdl.yml`, set `OSCAR_ENDPOINT` to the OSCAR cluster URL
without a trailing slash and `OSCAR_TOKEN` to a token authorized for the
service. From this directory, send the PDF bytes directly:

```bash
curl --fail-with-body -X POST \
  -H "Authorization: Bearer $OSCAR_TOKEN" \
  -H "Content-Type: application/pdf" \
  --data-binary @input.pdf \
  "$OSCAR_ENDPOINT/run/anydoc-http" -o output.md
test -s output.md
```

The response is Markdown as UTF-8 `text/plain`. The request body must be the
binary document itself, not multipart form data or base64-encoded data.
Conversion errors return HTTP 500; an empty conversion returns HTTP 422.
The CLI's `service run` base64-encodes file inputs and therefore does not
send the raw bytes expected by this HTTP service.
The CLI's `hub validate` does not support this raw-body curl acceptance test.

## Build and publish the image

From `crates/anydoc`, build and publish the image for AMD64 and ARM64.
Docker Buildx must support both platforms, and you must be logged in to GHCR
with permission to push:

```bash
cd docker
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t ghcr.io/grycap/anydoc-http:latest \
  --annotation "index:org.opencontainers.image.source=https://github.com/grycap/oscar-hub" \
  --annotation "index:org.opencontainers.image.licenses=MIT" \
  --push .
cd ..
```

## Local HTTP server

From `crates/anydoc`, build the image from the `docker` directory and start it:

```bash
docker build -t anydoc-http:local docker
docker run --rm -p 8080:8080 anydoc-http:local
```

Send a local request without OSCAR authentication:

```bash
curl --fail-with-body -X POST -H "Content-Type: application/pdf" \
  --data-binary @input.pdf http://localhost:8080/ -o output.md
curl --fail http://localhost:8080/health
```

`PORT` changes the listening port inside the container (default `8080`).
The image configured in `fdl.yml` must be available to the OSCAR cluster.
The `oscar-cli` checkout in this repository currently expects a script when
loading an FDL, so it cannot deploy this scriptless definition as-is.
