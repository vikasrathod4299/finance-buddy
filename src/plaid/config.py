import plaid
from plaid.api import plaid_api
from plaid.configuration import Configuration
from plaid.api_client import ApiClient
from src.config import settings

PLAID_ENVIRONMENTS = {
    'sandbox': 'https://sandbox.plaid.com',
    'development': 'https://development.plaid.com', 
    'production': 'https://production.plaid.com',
}

PLAID_ENV = getattr(settings, 'PLAID_ENV', 'sandbox')
PLAID_CLIENT_ID =  settings.PLAID_CLIENT_ID
PLAID_SECRET_KEY = settings.PLAID_SECRET_KEY

plaid_host = PLAID_ENVIRONMENTS.get(PLAID_ENV, PLAID_ENVIRONMENTS['sandbox'])



configuration = Configuration(
    host=plaid_host,
    api_key={
        'clientId': PLAID_CLIENT_ID,
        'secret': PLAID_SECRET_KEY,
        'version': '2020-09-14'  # API version
    }
)

# Create API client
api_client = ApiClient(configuration)
plaid_client = plaid_api.PlaidApi(api_client)
