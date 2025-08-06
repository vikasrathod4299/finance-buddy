from sqlalchemy import Column, String, Float, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from src.models import BaseModel

class PlaidConnection(BaseModel):
    """Plaid bank connection"""
    __tablename__ = "plaid_connections"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    item_id = Column(String(255), unique=True, nullable=False, index=True)
    access_token = Column(Text, nullable=False)
    institution_name = Column(String(255), nullable=False)
    status = Column(String(50), default="active")
    
    # Relationships
    user = relationship("User", back_populates="plaid_connections")
    accounts = relationship("PlaidAccount", back_populates="connection", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<PlaidConnection(item_id={self.item_id}, bank={self.institution_name})>"

class PlaidAccount(BaseModel):
    __tablename__ = "plaid_accounts"
    
    connection_id = Column(UUID(as_uuid=True), ForeignKey("plaid_connections.id"), nullable=False)
    account_id = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)
    subtype = Column(String(50), nullable=False)
    balance = Column(Float, nullable=False, default=0.0)
    currency = Column(String(3), default="USD")
    mask = Column(String(4), nullable=True)
    
    # Relationships
    connection = relationship("PlaidConnection", back_populates="accounts")
    
    def __repr__(self):
        return f"<PlaidAccount(name={self.name}, balance=${self.balance})>"