from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.database import get_db
from .serializers import (
    CreateLinkTokenRequest, LinkTokenResponse,
    ExchangeTokenRequest, ExchangeTokenResponse,
    CreateTestTokenRequest, CreateTestTokenResponse
)
from .controllers import PlaidController


router = APIRouter(prefix="/plaid", tags=["Plaid"])


@router.post("/create-link-token", response_model=LinkTokenResponse)
async def create_link_token(
    request: CreateLinkTokenRequest,
):
    """Create Plaid Link token"""
    controller = PlaidController()
    return await controller.create_link_token(request)


@router.post("/exchange-token", response_model=ExchangeTokenResponse)
async def exchange_token(
    request: ExchangeTokenRequest, 
    db: Session = Depends(get_db)
):
    """Exchange public token"""
    controller = PlaidController(db)
    return await controller.exchange_token(request)


@router.post("/create-test-token", response_model=CreateTestTokenResponse)
async def create_test_public_token(
    request: CreateTestTokenRequest
):
    """
    SANDBOX ONLY: Create a public token directly without Link flow
    This bypasses the normal Plaid Link process for testing purposes
    """
    controller = PlaidController()
    return await controller.create_test_public_token(request)