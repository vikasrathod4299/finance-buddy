from typing import Dict, Optional, Tuple
from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import uuid

from plaid.model.accounts_get_request import AccountsGetRequest
from plaid.model.link_token_create_request import LinkTokenCreateRequest
from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest
from plaid.model.country_code import CountryCode
from plaid.model.products import Products
from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
from plaid.model.institutions_get_by_id_request import InstitutionsGetByIdRequest
from plaid.model.identity_get_request import IdentityGetRequest

from src.repository import BaseRepository
from src.database import get_db
from .config import plaid_client
from .models import PlaidConnection, PlaidAccount
from .serializers import BankAccountResponse, BankConnectionResponse, UserBankIdentity


class PlaidConnectionService(BaseRepository[PlaidConnection]):
    """Plaid Connection service with repository functionality"""
    
    def __init__(self, db: Session = Depends(get_db)):
        super().__init__(PlaidConnection, db)


class PlaidAccountService(BaseRepository[PlaidAccount]):
    """Plaid Account service with repository functionality"""
    
    def __init__(self, db: Session = Depends(get_db)):
        super().__init__(PlaidAccount, db)


class PlaidService:
    """Main Plaid service for API operations"""
    
    def __init__(self, db: Session = Depends(get_db)):
        self.connection_service = PlaidConnectionService(db)
        self.account_service = PlaidAccountService(db)
    
    @staticmethod
    async def create_link_token(user_id: Optional[str] = None) -> str:
        """Create Plaid Link token"""
        try:
            client_user_id = user_id or f"temp_{uuid.uuid4().hex[:12]}"
            
            request = LinkTokenCreateRequest(
                products=[Products('identity'), Products('auth'), Products('transactions')],
                client_name="FastAPI Project",
                country_codes=[CountryCode('US')],
                language='en',
                user=LinkTokenCreateRequestUser(client_user_id=client_user_id)
            )
            
            response = plaid_client.link_token_create(request)
            return response['link_token']
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create link token: {str(e)}"
            )
    
    @staticmethod
    async def exchange_public_token(public_token: str) -> Tuple[str, str, BankConnectionResponse, UserBankIdentity]:
        """Exchange public token for access token and fetch bank data"""
        try:
            # Exchange token
            exchange_request = ItemPublicTokenExchangeRequest(public_token=public_token)
            exchange_response = plaid_client.item_public_token_exchange(exchange_request)
            
            access_token = exchange_response['access_token']
            item_id = exchange_response['item_id']
            
            # Get accounts
            accounts_request = AccountsGetRequest(access_token=access_token)
            accounts_response = plaid_client.accounts_get(accounts_request)
            
            # Get identity
            identity_request = IdentityGetRequest(access_token=access_token)
            identity_response = plaid_client.identity_get(identity_request)
            
            # Get institution name
            institution_name = "Unknown Bank"
            institution_id = accounts_response.get('item', {}).get('institution_id')
            if institution_id:
                try:
                    inst_request = InstitutionsGetByIdRequest(
                        institution_id=institution_id,
                        country_codes=[CountryCode('US')]
                    )
                    inst_response = plaid_client.institutions_get_by_id(inst_request)
                    institution_name = inst_response['institution']['name']
                except Exception:
                    pass
            
            # Process accounts
            accounts = []
            for account in accounts_response['accounts']:
                accounts.append(BankAccountResponse(
                    account_id=account['account_id'],
                    name=account['name'],
                    type=str(account['type']),
                    subtype=str(account['subtype']),
                    balance=account['balances']['current'] or 0,
                    currency=account['balances']['iso_currency_code'] or 'USD',
                    mask=account.get('mask')
                ))
            
            # Create bank connection
            bank_connection = BankConnectionResponse(
                item_id=item_id,
                institution_name=institution_name,
                accounts=accounts,
                connected_at=datetime.now()
            )
            
            # Extract user identity
            user_identity = PlaidService._extract_user_identity(identity_response)
            
            return bank_connection, user_identity, access_token
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to exchange token: {str(e)}"
            )
    
    @staticmethod
    def _extract_user_identity(identity_response: Dict) -> UserBankIdentity:
        """Extract user identity from Plaid response"""
        try:
            accounts = identity_response.get('accounts', [])
            if not accounts:
                return UserBankIdentity(full_name="Account Holder")
            
            owners = accounts[0].get('owners', [])
            if not owners:
                return UserBankIdentity(full_name="Account Holder")
            
            owner = owners[0]
            
            # Extract data
            names = owner.get('names', [])
            full_name = names[0] if names else "Account Holder"
            
            emails = owner.get('emails', [])
            email = emails[0].get('data') if emails else None
            
            return UserBankIdentity(
                full_name=full_name,
                email=email,
            )
            
        except Exception:
            return UserBankIdentity(full_name="Account Holder")