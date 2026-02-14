from .base import DomainManagerException


class DockerEventListenerException(DomainManagerException):
    """Exception raised for Docker event listener errors."""

    def __init__(self, message="Error in Docker Event Listener."):
        super().__init__(message)
