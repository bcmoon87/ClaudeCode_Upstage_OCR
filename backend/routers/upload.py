from fastapi import APIRouter

router = APIRouter()


@router.post("/upload")
async def upload_receipt():
    # Phase 2에서 구현: Upstage Vision LLM OCR 파싱
    return {"message": "Not implemented yet"}
