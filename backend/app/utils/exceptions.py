"""
Custom exceptions for the application
"""


class VoiceServiceException(Exception):
    """Exception raised for voice service errors"""
    pass


class IntegrationException(Exception):
    """Exception raised for integration errors with other services"""
    pass


class ConversationException(Exception):
    """Exception raised for conversation management errors"""
    pass


class ValidationException(Exception):
    """Exception raised for validation errors"""
    pass
