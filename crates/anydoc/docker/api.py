"""HTTP interface for local PDF-to-Markdown conversion."""
import os

import anydoc
import anyio
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse

conversion_limiter = anyio.CapacityLimiter(2)

def convert_to_markdown(content: bytes) -> str:
    doc_format = anydoc.format_from_bytes(content)
    return anydoc.to_markdown_bytes(content, format=doc_format)

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/", response_class=PlainTextResponse)
async def convert(request: Request):
    content = await request.body()

    try:
        markdown = await anyio.to_thread.run_sync(
            convert_to_markdown, content, limiter=conversion_limiter
        )
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Conversion failed: {error}")

    if not markdown.strip():
        raise HTTPException(status_code=422, detail="Conversion produced empty Markdown")
    return PlainTextResponse(markdown)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT") or "8080"))
