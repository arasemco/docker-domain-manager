import os

import docker

from src.managers import ProviderFactory, SubdomainManager
from src.utils.logger import logger


class EventHandler:
    def __init__(self, prefix: str, subdomain_manager):
        self.prefix = prefix
        self.subdomain_manager = subdomain_manager

    def handle(self, event):
        status = event.get("status")
        actor = event.get("Actor", {})
        attributes = actor.get("Attributes", {})

        if attributes.get(f"{self.prefix}.enabled") != "true":
            return

        fqdn = attributes.get(f"{self.prefix}.fqdn")
        if not fqdn:
            return

        if status == "create":
            self.subdomain_manager.add_subdomain(fqdn)
        elif status == "destroy":
            self.subdomain_manager.remove_subdomain(fqdn)


class DNM:
    def __init__(self):
        self.prefix = "dnm"
        self._init_subdomain_manager()
        self.event_handler = EventHandler(self.prefix, self.subdomain_manager)

    def _init_subdomain_manager(self):
        provider_name = os.getenv('DNM_PROVIDER')
        if provider_name is None:
            raise ValueError(f"Missing domain name provider! available providers: {ProviderFactory.list()}")

        provider = ProviderFactory.get_provider(name=provider_name)
        self.subdomain_manager = SubdomainManager(provider=provider)

    def run(self):
        docker_base_url = os.getenv('DNM_DOCKER_BASE_URL', 'unix://var/run/docker.sock')
        docker_client = docker.DockerClient(base_url=docker_base_url)

        filters = {
            "type": ["container"],
            "event": ["create", "destroy"],
        }

        print("Start listening...")
        for event in docker_client.events(decode=True, filters=filters):
            self.event_handler.handle(event)


def main():
    dnm = DNM()
    try:
        dnm.run()
    except KeyboardInterrupt:
        print("\n\nBye!\n")


if __name__ == '__main__':
    import logging

    logger.setLevel(logging.DEBUG)
    main()
