class DomainManagerException(Exception):
    """Base class for all exceptions in the Domain Manager project."""

    def __init__(self, message="An error occurred in the Domain Manager."):
        self.message = message
        super().__init__(self.message)
