import os
from typing import Type, Dict, List, Tuple, Union

from ..providers.abstract import SubdomainProvider
from ..utils.logger import logger
from ..exceptions.environment import (
    EnvironmentVariableConflictException,
    MissingEnvironmentVariableException,
    SecretFileNotFoundException
)

PROJECT_PREFIX = "DNM"
root = os.path.abspath(os.sep)
secrets_dir = os.path.join(root, 'run', 'secrets')


def _get_variable_value(env_key: str) -> str:
    """Get value from env or _FILE suffixed env"""
    direct_value = os.getenv(env_key)
    file_key = f"{env_key}_FILE"
    file_value = None
    env_file = os.getenv(file_key)

    if env_file:
        # Check if env_file is an absolute path
        if os.path.isabs(env_file) and os.path.isfile(env_file):
            secret_file_path = env_file
        else:
            # Treat as filename relative to secrets_dir
            secret_file_path = os.path.join(secrets_dir, env_file)
            if not os.path.isfile(secret_file_path):
                raise SecretFileNotFoundException(file_path=env_file, env_var=file_key)

        with open(secret_file_path, 'r') as f:
            file_value = f.read().rstrip('\n')

    if direct_value is not None and file_value is not None:
        raise EnvironmentVariableConflictException(
            var_name=env_key,
            file_var_name=file_key
        )

    return direct_value if direct_value is not None else file_value


def _get_variables(
        prefix: str,
        variables: Union[Tuple[str], List[str]],
        message: str = "required environment variables"
) -> Dict[str, str]:
    logger.debug(f"Fetching environment variables with prefix: {prefix}")

    result = {}
    for var in variables:
        env_key = f"{prefix}_{var}".upper()
        result[var] = _get_variable_value(env_key)

        lower_key = env_key.lower()
        if any(magic in lower_key for magic in ("api", "key", "secret", "token")):
            logger.debug(f"Fetched {env_key} = {'*' * len(str(result[var]))}")
        else:
            logger.debug(f"Fetched {env_key} = {result[var]}")

    missing = [key for key, value in result.items() if not value]
    if missing:
        missing_keys = [f"{prefix}_{key}".upper() for key in missing]
        missing_file_keys = [f"{key}_FILE" for key in missing_keys]
        error_msg = (
            f"Missing {message}: {', '.join(missing)}.\n"
            f"Please set either: {', '.join(missing_keys)} "
            f"or {', '.join(missing_file_keys)}"
        )
        logger.error(error_msg)
        raise MissingEnvironmentVariableException(missing_vars=missing_keys)

    logger.info(f"Successfully fetched variables with prefix: {prefix}")
    return result


def get_provider_keys(provider: Type[SubdomainProvider]) -> Dict[str, str]:
    provider_prefix = provider.__name__.replace("Provider", "").upper()
    prefix = f"{PROJECT_PREFIX}_{provider_prefix}"
    return _get_variables(
        prefix=prefix,
        variables=provider.keys,
        message=f"API keys for provider '{provider.name}'"
    )


def get_provider_details(provider: Type[SubdomainProvider]) -> Dict[str, str]:
    return _get_variables(
        prefix=PROJECT_PREFIX,
        variables=provider.details,
        message="domain details"
    )


def get_docker_configuration(variables: Union[Tuple[str], List[str]]) -> Dict[str, str]:
    return _get_variables(
        prefix=f"{PROJECT_PREFIX}_DOCKER",
        variables=variables,
        message="Docker configuration"
    )
