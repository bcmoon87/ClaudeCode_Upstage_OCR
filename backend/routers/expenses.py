from fastapi import APIRouter

router = APIRouter()


@router.get("/expenses")
async def list_expenses():
    # Phase 3에서 구현: 날짜 필터링 포함
    return []


@router.delete("/expenses/{expense_id}")
async def delete_expense(expense_id: str):
    # Phase 3에서 구현
    return {"message": "Not implemented yet"}


@router.put("/expenses/{expense_id}")
async def update_expense(expense_id: str):
    # Phase 3에서 구현
    return {"message": "Not implemented yet"}
