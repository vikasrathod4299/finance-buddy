class EmailServiceError(Exception):
    """Base exception for email service errors"""
    pass

class EmailTemplateError(EmailServiceError):
    """Raised when email template rendering fails"""
    pass