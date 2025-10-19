"""
Product model
"""
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Product(Base):
    """Product model for database storage"""
    
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    uniq_id = Column(String(255), unique=True, index=True, nullable=False)
    title = Column(String(500), nullable=False)
    brand = Column(String(255), nullable=True)
    material = Column(String(255), nullable=True)
    color = Column(String(100), nullable=True)
    price = Column(Float, nullable=False)
    image = Column(Text, nullable=True)
    description = Column(Text, nullable=True)
    category = Column(String(255), nullable=True)
    in_stock = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "uniq_id": self.uniq_id,
            "title": self.title,
            "brand": self.brand,
            "material": self.material,
            "color": self.color,
            "price": self.price,
            "image": self.image,
            "description": self.description,
            "category": self.category,
            "in_stock": self.in_stock,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
