from pydantic import BaseModel, Field, validator, field_validator
from typing import Optional, List
from datetime import datetime
from src.plaid.enums import AccountTypeEnum

# Request Serializers
class CreateLinkTokenRequest(BaseModel):
    """Create Plaid Link token"""
    user_id: Optional[str] = None

class ExchangeTokenRequest(BaseModel):
    """Exchange Plaid public token"""
    public_token: str = Field(..., min_length=1)
    
    @field_validator('public_token')  
    @classmethod
    def validate_token(cls, v):
        if not v.startswith('public-'):
            raise ValueError('Invalid public token format')
        return v

# Response Serializers  
class BankAccountResponse(BaseModel):
    """Bank account response"""
    account_id: str
    name: str
    type: AccountTypeEnum
    subtype: str
    balance: float
    currency: str = "USD"
    mask: Optional[str] = None
    
    @validator('balance')
    def round_balance(cls, v):
        return round(v, 2)

class BankConnectionResponse(BaseModel):
    """Bank connection response"""
    item_id: str
    institution_name: str
    accounts: List[BankAccountResponse]
    status: str = "active"
    connected_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class UserBankIdentity(BaseModel):
    """User identity from bank"""
    full_name: str
    email: Optional[str] = None

class LinkTokenResponse(BaseModel):
    """Link token response"""
    link_token: str

class ExchangeTokenResponse(BaseModel):
    """Exchange token response"""
    message: str
    session_id: str
    user_identity: UserBankIdentity

class CreateTestTokenRequest(BaseModel):
    institution_id: str = "ins_109508" 
    initial_products: List[str] = ["auth", "identity", "transactions"]
    
class CreateTestTokenResponse(BaseModel):
    public_token: str
    institution_id: str
    message: str