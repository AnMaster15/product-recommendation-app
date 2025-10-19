"""
Recommendation schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class RecommendationRequest(BaseModel):
    """Schema for recommendation request"""
    text: Optional[str] = Field(None, max_length=1000)
    query_type: str = Field(..., regex="^(text|image)$")
    metadata: Optional[Dict[str, Any]] = None


class RecommendationResponse(BaseModel):
    """Schema for recommendation response"""
    recommendations: List[Dict[str, Any]]
    query_type: str
    response_time: Optional[float] = None
    total_results: int


class RecommendationHistory(BaseModel):
    """Schema for recommendation history"""
    id: int
    user_id: Optional[int] = None
    query_type: str
    query_text: Optional[str] = None
    query_metadata: Optional[Dict[str, Any]] = None
    recommended_products: List[Dict[str, Any]]
    response_time: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
