from .base import DomainManagerException


class InvalidDomainException(DomainManagerException):
    """Exception raised for invalid domain names."""

    def __init__(self, domain, message="The domain name provided is not valid"):
        self.domain = domain
        self.message = f"{message}: {domain}"
        super().__init__(self.message)


class ProviderNotRegisteredException(DomainManagerException):
    """Exception raised when attempting to use an unregistered provider."""

    def __init__(self, provider_name, message="Provider is not registered."):
        self.provider_name = provider_name
        self.message = f"{message}: {provider_name}"
        super().__init__(self.message)


class SubdomainActionFailedException(DomainManagerException):
    """Exception raised when subdomain action fails."""

    def __init__(self, subdomain, action, message="Subdomain action failed."):
        self.subdomain = subdomain
        self.action = action
        self.message = f"{message} Action: {action}, Subdomain: {subdomain}"
        super().__init__(self.message)


class DockerEventListenerException(DomainManagerException):
    """Exception raised for Docker event listener errors."""

    def __init__(self, message="Error in Docker Event Listener."):
        super().__init__(message)


class AuthenticationFailedException(DomainManagerException):
    """Exception raised for authentication failures."""

    def __init__(self, provider_name, message="Authentication failed for provider."):
        self.provider_name = provider_name
        self.message = f"{message}: {provider_name}"
        super().__init__(self.message)
