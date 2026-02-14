from abc import ABC, abstractmethod
from typing import Dict, Type, Tuple

from ..utils.logger import logger
from ..utils.validators import validate_domain


class APIBaseProvider:
    name: str
    keys: Tuple[str]
    details: Tuple[str] = ('domain_name', 'target')
    _providers: Dict[str, Type['APIBaseProvider']] = {}

    def __init_subclass__(cls, *args, **kwargs):
        super().__init_subclass__(*args, **kwargs)
        cls.name = cls.__name__.replace('Provider', '')
        logger.debug(f"Registering provider class: {cls.name}")
        if cls in (APIBaseProvider, SubdomainProvider):
            return
        APIBaseProvider._providers[cls.name.upper()] = cls

    def __init__(self, domain_name: str, target: str):
        self.domain_name = validate_domain(domain_name)
        self.target = validate_domain(target)
        self.target = self.target if self.target.endswith(".") else f"{self.target}."


class SubdomainProvider(ABC, APIBaseProvider):
    @abstractmethod
    def authenticate(self) -> None:
        """
        Authenticate with the DNS provider's API.

        This method should establish a connection or session with the provider
        and verify that the provided credentials are valid.

        Raises:
            AuthenticationFailedException: If authentication fails.
        """

    @abstractmethod
    def check_subdomain(self, subdomain: str) -> bool:
        """
        Check if a subdomain exists in the DNS zone.

        Args:
            subdomain: The subdomain name to check (without the base domain).

        Returns:
            True if the subdomain record exists, False otherwise.

        Example:
            >>> self.check_subdomain("www")
            True
        """

    @abstractmethod
    def add_subdomain(self, subdomain: str) -> None:
        """
        Add a new subdomain record to the DNS zone.

        Args:
            subdomain: The subdomain name to add (without the base domain).

        The method should create a CNAME record pointing to the configured target.

        Example:
            >>> self.add_subdomain("api")
            None
        """

    @abstractmethod
    def remove_subdomain(self, subdomain: str) -> None:
        """
        Remove an existing subdomain record from the DNS zone.

        Args:
            subdomain: The subdomain name to remove (without the base domain).

        If multiple records exist for the same subdomain, all should be removed.

        Example:
            >>> self.remove_subdomain("old-service")
            None
        """
