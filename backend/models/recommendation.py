"""
Recommendation tracking model
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Float
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Recommendation(Base):
    """Recommendation tracking model"""
    
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    query_type = Column(String(50), nullable=False)  # 'text' or 'image'
    query_text = Column(String(1000), nullable=True)
    query_metadata = Column(JSON, nullable=True)  # Store image metadata, etc.
    recommended_products = Column(JSON, nullable=False)  # Store product IDs
    response_time = Column(Float, nullable=True)  # Response time in seconds
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="recommendations")
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "query_type": self.query_type,
            "query_text": self.query_text,
            "query_metadata": self.query_metadata,
            "recommended_products": self.recommended_products,
            "response_time": self.response_time,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
