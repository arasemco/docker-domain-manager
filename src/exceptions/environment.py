from .base import DomainManagerException


class EnvironmentVariableException(DomainManagerException):
    """Exception raised for environment variable errors."""

    def __init__(self, message="Environment variable error occurred."):
        super().__init__(message)


class MissingEnvironmentVariableException(EnvironmentVariableException):
    """Exception raised when required environment variables are missing."""

    def __init__(self, missing_vars, message="Required environment variables are missing"):
        self.missing_vars = missing_vars
        self.message = f"{message}: {', '.join(missing_vars)}"
        super().__init__(self.message)


class EnvironmentVariableConflictException(EnvironmentVariableException):
    """Exception raised when both standard and _FILE environment variables are set."""

    def __init__(self, var_name, file_var_name, message="Environment variable conflict"):
        self.var_name = var_name
        self.file_var_name = file_var_name
        self.message = f"{message}: Both {var_name} and {file_var_name} are set"
        super().__init__(self.message)


class SecretFileNotFoundException(EnvironmentVariableException):
    """Exception raised when a secret file specified by _FILE env var does not exist."""

    def __init__(self, file_path, env_var, message="Secret file not found"):
        self.file_path = file_path
        self.env_var = env_var
        self.message = f"{message}: {file_path} (from {env_var})"
        super().__init__(self.message)
