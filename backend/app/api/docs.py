from __future__ import annotations
import json
import os
import shutil
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File

from app.db import (
    get_doc_by_id,
    get_docs_gallery,
    delete_doc_from_db,
)
from app.state import state

router = APIRouter()


@router.get("/docs")
async def list_docs(
    tags: str = None,       # comma-separated tag names
    tag_mode: str = "or",   # "or" | "and"
    q: str = None,
    sort: str = "recent",
    # shortcut: -1 = whole library in one response (no pagination); add paging if libraries reach many thousands of docs
    limit: int = -1,
    offset: int = 0,
):
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    return get_docs_gallery(
        state.conn, tags=tag_list, tag_mode=tag_mode, q=q, sort=sort, limit=limit, offset=offset
    )


@router.get("/docs/indexing")
async def list_indexing_docs():
    """Returns docs currently being ingested (status=indexing)."""
    rows = state.conn.execute(
        "SELECT id, title FROM doc WHERE status = 'indexing' ORDER BY added_at DESC"
    ).fetchall()
    return [{"id": r["id"], "title": r["title"], "pct": 0} for r in rows]


@router.get("/docs/{doc_id:int}")
async def get_doc(doc_id: int):
    doc = get_doc_by_id(state.conn, doc_id)
    if not doc:
        raise HTTPException(404, "Document not found")
    return doc


@router.post("/docs/upload")
async def upload_doc(file: UploadFile = File(...)):
    safe_name = Path(file.filename).name
    if not safe_name.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are accepted")

    tmp_dir = os.path.join(state.config.data_dir, "uploads_tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    os.makedirs(state.config.pdf_dir, exist_ok=True)

    tmp_path = os.path.join(tmp_dir, safe_name)
    with open(tmp_path, "wb") as f:
        while chunk := await file.read(1 << 20):  # 1 MB chunks
            f.write(chunk)

    dest = os.path.join(state.config.pdf_dir, safe_name)
    shutil.move(tmp_path, dest)

    await state.queue.enqueue(dest)
    return {"status": "queued", "filename": safe_name}


@router.post("/docs/{doc_id:int}/reindex")
async def reindex_doc(doc_id: int):
    doc = get_doc_by_id(state.conn, doc_id)
    if not doc:
        raise HTTPException(404, "Document not found")
    pdf_path = os.path.join(state.config.pdf_dir, doc["path"])
    if not os.path.isfile(pdf_path):
        raise HTTPException(404, f"PDF file not found on disk: {doc['path']}")
    await state.queue.enqueue(pdf_path, force=True)
    return {"status": "queued"}


@router.get("/docs/{doc_id:int}/page/{page_num:int}/text")
async def get_page_text(doc_id: int, page_num: int):
    doc = get_doc_by_id(state.conn, doc_id)
    if not doc:
        raise HTTPException(404, "Document not found")
    text_path = os.path.join(
        state.config.pages_dir(doc["hash"]), "text", f"{page_num:04d}.json"
    )
    if not os.path.isfile(text_path):
        return []
    with open(text_path, encoding="utf-8") as f:
        return json.load(f)


@router.delete("/docs/{doc_id:int}")
async def delete_doc(doc_id: int):
    doc = get_doc_by_id(state.conn, doc_id)
    if not doc:
        raise HTTPException(404, "Document not found")

    cache_dir = state.config.pages_dir(doc["hash"])
    cover_path = os.path.join(state.config.covers_dir, f"{doc['hash']}.webp")
    pdf_path = os.path.join(state.config.pdf_dir, doc["path"])

    if os.path.exists(cache_dir):
        shutil.rmtree(cache_dir, ignore_errors=True)
    if os.path.exists(cover_path):
        os.remove(cover_path)
    if os.path.isfile(pdf_path):
        os.remove(pdf_path)

    delete_doc_from_db(state.conn, doc_id)
    return {"status": "deleted"}
