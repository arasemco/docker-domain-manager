import requests

from src.exceptions.custom_exceptions import AuthenticationFailedException
from src.utils.logger import logger
from src.providers.abstract import SubdomainProvider


class CloudflareProvider(SubdomainProvider):
    keys = ('api_token',)

    def __init__(self, api_token, domain_name, target):
        super().__init__(domain_name, target)
        self.base_url = "https://api.cloudflare.com/client/v4"
        self._api_token = api_token
        self._session = requests.Session()
        self.authenticate()

    def authenticate(self):
        self._session.headers.update({
            "Authorization": f"Bearer {self._api_token}",
            "Content-Type": "application/json"
        })

        # Validate credentials
        try:
            response = self._session.get(f"{self.base_url}/user/tokens/verify")
            response.raise_for_status()
            result = response.json()
            if not result.get("success", False):
                raise ValueError("Token verification failed")
            logger.info("Cloudflare authentication successful")
        except Exception as e:
            logger.error(f"Cloudflare authentication failed: {e}")
            raise AuthenticationFailedException(provider_name="Cloudflare")

    def _get_zone_id(self):
        url = f"{self.base_url}/zones"
        params = {"name": self.domain_name}
        response = self._session.get(url, params=params)
        response.raise_for_status()
        zones = response.json().get("result", [])

        if not zones:
            logger.error(f"Zone ID for domain '{self.domain_name}' not found.")
            raise ValueError(f"Zone ID for domain '{self.domain_name}' not found.")

        return zones[0]["id"]

    def _get_record_id(self, zone_id, subdomain):
        url = f"{self.base_url}/zones/{zone_id}/dns_records"
        params = {"type": "CNAME", "name": f"{subdomain}.{self.domain_name}"}
        response = self._session.get(url, params=params)
        response.raise_for_status()
        records = response.json().get("result", [])

        if not records:
            logger.warning(f"No records found for subdomain '{subdomain}' in domain '{self.domain_name}'")
            return None

        return records[0]["id"]

    def add_subdomain(self, subdomain: str):
        zone_id = self._get_zone_id()

        self._session.post(
            f"{self.base_url}/zones/{zone_id}/dns_records",
            json={
                "type": "CNAME",
                "name": f"{subdomain}.{self.domain_name}",
                "content": self.target,
                "ttl": 3600,
                "proxied": False
            }
        ).raise_for_status()

    def remove_subdomain(self, subdomain: str):
        zone_id = self._get_zone_id()
        record_id = self._get_record_id(zone_id, subdomain)

        if not record_id:
            return

        self._session.delete(f"{self.base_url}/zones/{zone_id}/dns_records/{record_id}").raise_for_status()

    def check_subdomain(self, subdomain: str) -> bool:
        zone_id = self._get_zone_id()
        record_id = self._get_record_id(zone_id, subdomain)
        exists = record_id is not None
        return exists
