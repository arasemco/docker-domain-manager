from .base import DomainManagerException


class InvalidDomainException(DomainManagerException):
    """Exception raised for invalid domain names."""

    def __init__(self, domain, message="The domain name provided is not valid"):
        self.domain = domain
        self.message = f"{message}: {domain}"
        super().__init__(self.message)


class SubdomainActionFailedException(DomainManagerException):
    """Exception raised when subdomain action fails."""

    def __init__(self, subdomain, action, message="Subdomain action failed."):
        self.subdomain = subdomain
        self.action = action
        self.message = f"{message} Action: {action}, Subdomain: {subdomain}"
        super().__init__(self.message)
