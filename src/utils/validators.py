from typing import Optional, AnyStr

import validators

from src.exceptions.custom_exceptions import InvalidDomainException
from src.utils.logger import logger


def validate_domain(name: AnyStr):
    logger.debug(f"Validating domain name: {name}")
    name_str = str(name).rstrip('.')
    if not validators.domain(name_str):
        logger.error(f"Invalid domain name: {name}")
        raise InvalidDomainException(f"The domain name '{name}' is not valid.")
    logger.info(f"Domain name '{name}' is valid.")
    return name_str


def extract_subdomain(full_domain: AnyStr, base_domain: AnyStr) -> Optional[AnyStr]:
    logger.debug(f"Extracting subdomain from full_domain: {full_domain}, base_domain: {base_domain}")

    full = str(full_domain).rstrip('.').lower()
    base = str(base_domain).rstrip('.').lower()

    if not validators.domain(base):
        logger.error(f"Invalid base domain: {base_domain}")
        return None

    if not full.endswith(f".{base}") and full != base:
        logger.debug(f"Full domain '{full}' is not a subdomain of '{base}'")
        return None

    if full == base:
        return None

    subdomain = full[:-len(base) - 1]
    logger.info(f"Extracted subdomain: {subdomain}")
    return subdomain
