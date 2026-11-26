"""Report generation and export schemas."""
import uuid
from datetime import datetime
from typing import Optional, Literal, Dict, Any
from pydantic import BaseModel, Field


class ReportGenerateRequest(BaseModel):
    report_type: Literal["json", "csv", "markdown", "pdf"] = Field(..., description="Format for export.")
    date_range_start: Optional[datetime] = None
    date_range_end: Optional[datetime] = None


class ReportResponse(BaseModel):
    id: uuid.UUID
    report_type: str
    download_filename: str
    content: str  # Plain text / Markdown / CSV or Base64 encoded PDF
    created_at: datetime
    summary_metrics: Dict[str, Any]
