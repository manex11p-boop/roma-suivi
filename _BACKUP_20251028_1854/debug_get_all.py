from src.data.local_repository import LocalRepository


repo = LocalRepository("roma.db")

envois = repo.get_all_envois()

print(f"Nombre d'envois: {len(envois)}")


# Chercher notre envoi de test

for envoi in envois:

    if envoi["id"] == "env_94e8e2ba":

        print(f'✅ Envoi trouvé: {envoi["id"]} - {envoi["ref"]} - {envoi["client"]}')

        break

else:

    print("❌ Envoi env_94e8e2ba non trouvé dans get_all_envois()")


# Afficher les 3 premiers IDs

print("\nPremiers envois:")

for i, envoi in enumerate(envois[:3]):

    print(
        f'{i+1}. ID: {envoi["id"]}, Ref: {envoi.get("ref", "")}, Client: {envoi.get("client", "")}'
    )
