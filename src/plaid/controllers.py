from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from .service import PlaidService
from .serializers import (
    CreateLinkTokenRequest, LinkTokenResponse,
    ExchangeTokenRequest, ExchangeTokenResponse,
    CreateTestTokenRequest, CreateTestTokenResponse
)
from src.users.service import UserService
from .config import plaid_client


class PlaidController:
    def __init__(self, db: Session = None):
        self.db = db
        if db:
            self.user_service = UserService(db)
    
    async def create_link_token(
        self, 
        request: CreateLinkTokenRequest
    ) -> LinkTokenResponse:
        """Create Plaid Link token"""
        try:
            user_id = request.user_id if request.user_id else None
            link_token = await PlaidService.create_link_token(user_id)
            
            return LinkTokenResponse(
                link_token=link_token,
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create link token: {str(e)}"
            )
    
    async def exchange_token(
        self, 
        request: ExchangeTokenRequest
    ) -> ExchangeTokenResponse:
        """Exchange public token"""
        try:
            bank_connection, user_identity, access_token = await PlaidService.exchange_public_token(
                request.public_token
            )
            
            session_id = self.user_service.create_temp_session(
                bank_connection, 
                user_identity, 
                access_token
            )

            return ExchangeTokenResponse(
                message=f"Successfully connected {bank_connection.institution_name}",
                session_id=session_id,
                user_identity=user_identity,
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to exchange token: {str(e)}"
            )
    
    async def create_test_public_token(
        self, 
        request: CreateTestTokenRequest
    ) -> CreateTestTokenResponse:
        """
        SANDBOX ONLY: Create a public token directly without Link flow
        This bypasses the normal Plaid Link process for testing purposes
        """
        try:
            products_list = []
            for product in request.initial_products:
                products_list.append(product)
            
            sandbox_request = {
                "institution_id": request.institution_id,
                "initial_products": products_list
            }

            response = plaid_client.sandbox_public_token_create(sandbox_request)
            public_token = response['public_token']
            
            return CreateTestTokenResponse(
                public_token=public_token,
                institution_id=request.institution_id,
                message=f"Test public token created for institution {request.institution_id}"
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create test token: {str(e)}"
            )