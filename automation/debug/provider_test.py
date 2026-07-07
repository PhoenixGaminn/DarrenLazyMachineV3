from automation.repositories.provider_repository import ProviderRepository


repo = ProviderRepository()

print()

print(f"Loaded {repo.count()} providers")

print()

for provider in repo.all():

    print(provider)