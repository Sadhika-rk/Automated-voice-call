"""
routes/dashboard.py
-------------------
Dashboard statistics endpoints used by the React frontend.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.schemas.dashboard import DashboardStats

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats, summary="Get overview statistics for the dashboard")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """
    Returns aggregated call counts and averages.
    Uses the admin.view_dashboard_stats database view.
    """
    result = await db.execute(text("SELECT * FROM admin.view_dashboard_stats"))
    row = result.mappings().one_or_none()

    if row is None:
        # Return zeros if no data yet
        return DashboardStats(
            admission_total=0, admission_completed=0, admission_failed=0,
            admission_unanswered=0, admission_in_progress=0, admission_needs_followup=0,
            admission_avg_duration=None,
            alumni_total=0, alumni_completed=0, alumni_failed=0,
            alumni_unanswered=0, alumni_in_progress=0, alumni_needs_followup=0,
            alumni_avg_duration=None,
            grand_total_calls=0, grand_total_completed=0,
        )

    return DashboardStats(
        admission_total         = row["admission_total"] or 0,
        admission_completed     = row["admission_completed"] or 0,
        admission_failed        = row["admission_failed"] or 0,
        admission_unanswered    = row["admission_unanswered"] or 0,
        admission_in_progress   = row["admission_in_progress"] or 0,
        admission_needs_followup= row["admission_needs_followup"] or 0,
        admission_avg_duration  = row["admission_avg_duration"],
        alumni_total            = row["alumni_total"] or 0,
        alumni_completed        = row["alumni_completed"] or 0,
        alumni_failed           = row["alumni_failed"] or 0,
        alumni_unanswered       = row["alumni_unanswered"] or 0,
        alumni_in_progress      = row["alumni_in_progress"] or 0,
        alumni_needs_followup   = row["alumni_needs_followup"] or 0,
        alumni_avg_duration     = row["alumni_avg_duration"],
        grand_total_calls       = row["grand_total_calls"] or 0,
        grand_total_completed   = row["grand_total_completed"] or 0,
    )


@router.get("/daily-chart", summary="Get daily call counts for the past 30 days")
async def get_daily_chart(db: AsyncSession = Depends(get_db)):
    """
    Returns data formatted for Chart.js line charts.
    """
    result = await db.execute(
        text("SELECT * FROM admin.view_daily_call_counts ORDER BY call_date DESC, category")
    )
    rows = result.mappings().all()

    # Separate into admission and alumni series
    admission_series = []
    alumni_series    = []

    for row in rows:
        item = {
            "date":      row["call_date"].isoformat() if row["call_date"] else None,
            "total":     row["total_calls"] or 0,
            "completed": row["completed"] or 0,
            "failed":    row["failed"] or 0,
        }
        if row["category"] == "admission":
            admission_series.append(item)
        else:
            alumni_series.append(item)

    return {
        "admission": admission_series,
        "alumni":    alumni_series,
    }


@router.get("/recent-calls", summary="Get the 20 most recent calls across both workflows")
async def get_recent_calls(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("SELECT * FROM admin.view_recent_calls LIMIT 20")
    )
    rows = result.mappings().all()
    return [dict(row) for row in rows]
