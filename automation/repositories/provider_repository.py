from automation.models.provider import Provider
from automation.repositories.base_repository import BaseRepository


class ProviderRepository(BaseRepository):

    def __init__(self):

        super().__init__("providers.xlsx")

        self.providers = {}

        self.build()

    def build(self):

        for _, row in self.rows():

            provider = Provider(

                active=row["Active"].strip().lower() == "yes",

                provider_id=row["Provider ID"].strip(),

                display_name=row["Display Name"].strip(),

                npi=row["NPI"].strip(),

                credentials=row["Credentials"].strip(),

                specialty=row["Specialty"].strip(),

                taxonomy=row["Taxonomy"].strip(),

                office=row["Office"].strip(),

                notes=row["Notes"].strip(),

            )

            self.providers[provider.provider_id] = provider

    def get(self, provider_id):

        provider = self.providers.get(provider_id)

        if provider is None:
            raise KeyError(f"Provider '{provider_id}' not found.")

        return provider

    def all(self):

        return list(self.providers.values())