import time
import random

import ovh
from requests import Response

from src.exceptions.custom_exceptions import AuthenticationFailedException
from src.utils.logger import logger
from src.providers.abstract import SubdomainProvider


class OVHProvider(SubdomainProvider):
    keys = ('application_key', 'application_secret', 'consumer_key')

    def __init__(self, application_key, application_secret, consumer_key, domain_name, target):
        super().__init__(domain_name, target)
        self._application_key = application_key
        self._application_secret = application_secret
        self._consumer_key = consumer_key

        self.client = None
        self.authenticate()

    def authenticate(self):
        self.client = ovh.Client(
            endpoint='ovh-eu',
            application_key=self._application_key,
            application_secret=self._application_secret,
            consumer_key=self._consumer_key
        )

        # Validate credentials
        try:
            # Test API call - get current credential info
            print(369, self.client.get('/auth/currentCredential'))
            logger.info("OVH authentication successful")
        except ovh.exceptions.APIError as e:
            logger.error(f"OVH authentication failed: {e}")
            raise AuthenticationFailedException(provider_name="OVH")

    def _refresh_zone(self) -> Response:
        return self.client.post(f'/domain/zone/{self.domain_name}/refresh')

    def _get_record_ids(self, subdomain):
        return self.client.get(
            f'/domain/zone/{self.domain_name}/record',
            fieldType='CNAME',
            subDomain=subdomain
        )

    def add_subdomain(self, subdomain: str):
        self.client.post(
            f'/domain/zone/{self.domain_name}/record',
            fieldType='CNAME',
            subDomain=subdomain,
            target=self.target,
            ttl=0
        )
        self._refresh_zone()

    def remove_subdomain(self, subdomain: str):
        records = self._get_record_ids(subdomain)

        if not records:
            logger.warning(f"No records found for subdomain '{subdomain}' in domain '{self.domain_name}'")
            return

        for record_id in records:
            logger.debug(f"Deleting record ID: {record_id} for subdomain: {subdomain}")
            self.client.delete(f'/domain/zone/{self.domain_name}/record/{record_id}')
            delay = random.uniform(a=0.1, b=0.5)
            logger.debug(f"Sleeping for {delay} seconds before deleting the next record (if any)")
            time.sleep(delay)

        self._refresh_zone()

    def check_subdomain(self, subdomain: str) -> bool:
        records = self._get_record_ids(subdomain)
        exists = len(records) > 0
        return exists
