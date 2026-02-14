from .base import DomainManagerException


class ProviderNotRegisteredException(DomainManagerException):
    """Exception raised when attempting to use an unregistered provider."""

    def __init__(self, provider_name, message="Provider is not registered."):
        self.provider_name = provider_name
        self.message = f"{message}: {provider_name}"
        super().__init__(self.message)


class AuthenticationFailedException(DomainManagerException):
    """Exception raised for authentication failures."""

    def __init__(self, provider_name, message="Authentication failed for provider."):
        self.provider_name = provider_name
        self.message = f"{message}: {provider_name}"
        super().__init__(self.message)
