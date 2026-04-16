from fastapi import APIRouter

router = APIRouter()


@router.get("/summary")
async def get_summary():
    # Phase 3에서 구현: 월별 필터링 포함
    return {"total_amount": 0, "this_month_amount": 0, "category_summary": []}
