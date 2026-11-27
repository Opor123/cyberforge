from fastapi import APIRouter, Request

router = APIRouter(tags=["system"])


@router.get("/health")
def health(request: Request):
    db = request.app.state.db
    version = db.execute("SELECT MAX(version) FROM schema_version").fetchone()[0]
    return {"status": "ok", "schema_version": version, "content": request.app.state.content_counts}
