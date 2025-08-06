from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import uuid
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.redis_client import session_manager
from src.auth.service import AuthService
from src.plaid.serializers import BankConnectionResponse, UserBankIdentity
from src.config import settings
from src.repository import BaseRepository
from .models import User

# Import the Plaid services instead of repositories
from src.plaid.service import PlaidConnectionService, PlaidAccountService

class UserService(BaseRepository[User]):
    """User service with Redis-based temporary session storage"""
    
    def __init__(self, db: Session):  
        super().__init__(User, db)  
        self.session_manager = session_manager
        
        # Use Plaid services that inherit from BaseRepository
        self.plaid_connection_service = PlaidConnectionService(db)
        self.plaid_account_service = PlaidAccountService(db)
    
    def create_temp_session(self, bank_connection: BankConnectionResponse, user_identity: UserBankIdentity, access_token: str) -> str:
        """Create temporary session for Create Account"""
        session_id = str(uuid.uuid4())
        
        session_data = {
            'bank_connection': bank_connection.model_dump(),
            'user_identity': user_identity.model_dump(),
            'access_token': access_token, 
            'created_at': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(hours=2)).isoformat()
        }
        
        # Store in Redis with 2-hour TTL
        success = self.session_manager.create_session(
            session_id, 
            session_data, 
            ttl=settings.REDIS_TIMEOUT # 1 hour
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create session"
            )
        
        return session_id
    
    def get_temp_session(self, session_id: str) -> Optional[Dict]:
        """Get temporary session data from Redis"""
        return self.session_manager.get_session(session_id)
    
    def delete_temp_session(self, session_id: str) -> bool:
        """Delete temporary session from Redis"""
        return self.session_manager.delete_session(session_id)
    
    async def complete_registration(self, session_id: str, email: str, password: str) -> Dict[str, Any]:
        """Complete user registration AND save Plaid connection data"""
        try:
            session = self.get_temp_session(session_id)
            if not session:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid or expired session"
                )
            
            # Use inherited BaseRepository method
            existing_user = self.find_one(email=email)
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already exists"
                )
            
            user_identity = session['user_identity']
            bank_connection_data = session['bank_connection']
            access_token = session['access_token']
            
            user_data = {
                'email': email,
                'password': AuthService.hash_password(password),
                'full_name': user_identity['full_name'],
                'is_verified': True,
                'onboarding_completed': False,
            }
            
            # Use inherited BaseRepository method
            user = self.create(user_data)  
            
            connection_data = {
                'user_id': user.id,
                'item_id': bank_connection_data['item_id'],
                'access_token': access_token,
                'institution_name': bank_connection_data['institution_name'],
                'status': bank_connection_data.get('status', 'active')
            }
            
            # Use PlaidConnectionService (inherits BaseRepository methods)
            plaid_connection = self.plaid_connection_service.create(connection_data)
            
            account_data_list = []
            for account in bank_connection_data['accounts']:
                account_data_list.append({
                    'connection_id': plaid_connection.id,
                    'account_id': account['account_id'],
                    'name': account['name'],
                    'type': account['type'],
                    'subtype': account['subtype'],
                    'balance': account['balance'],
                    'currency': account['currency'],
                    'mask': account.get('mask')
                })
            
            # Use PlaidAccountService (inherits BaseRepository methods)
            self.plaid_account_service.create_many(account_data_list)
            
            self.delete_temp_session(session_id)
            
            return {
                'user': user,
                'plaid_connection': plaid_connection,
                'total_accounts': len(account_data_list),
                'total_balance': sum(acc['balance'] for acc in account_data_list),
                'bank_name': bank_connection_data['institution_name']
            }
            
        except HTTPException:
            raise
        except Exception as e:
            # Rollback will happen automatically due to transaction
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Registration failed: {str(e)}"
            )