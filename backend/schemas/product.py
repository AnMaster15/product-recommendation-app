"""
Product schemas
"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class ProductBase(BaseModel):
    """Base product schema"""
    uniq_id: str = Field(..., min_length=1, max_length=255)
    title: str = Field(..., min_length=1, max_length=500)
    brand: Optional[str] = Field(None, max_length=255)
    material: Optional[str] = Field(None, max_length=255)
    color: Optional[str] = Field(None, max_length=100)
    price: float = Field(..., gt=0)
    image: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=255)
    in_stock: bool = True


class ProductCreate(ProductBase):
    """Schema for creating a product"""
    pass


class ProductUpdate(BaseModel):
    """Schema for updating a product"""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    brand: Optional[str] = Field(None, max_length=255)
    material: Optional[str] = Field(None, max_length=255)
    color: Optional[str] = Field(None, max_length=100)
    price: Optional[float] = Field(None, gt=0)
    image: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=255)
    in_stock: Optional[bool] = None


class ProductResponse(ProductBase):
    """Schema for product response"""
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ProductRecommendation(BaseModel):
    """Schema for product recommendation"""
    id: str
    title: str
    price: float
    image: Optional[str] = None
    generated_description: str
