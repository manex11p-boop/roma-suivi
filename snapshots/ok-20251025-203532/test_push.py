from src.models import EnvoiPayload
from src.supabase_client import assert_supabase_online
from src.sync.envois_sync import upsert_envoi


assert_supabase_online()








payload = EnvoiPayload(


    reference="SITEA-20251024-0001",


    site_code="SITEA",


    type="Pièces",


    description="Courroie",


    expediteur="Dépôt A",


    destinataire="Site A",


    adresse="Zone Industrielle",


    statut="envoyé",


    qte_prevue=10,


    qte_recue=8,


    poids_kg=12.5,


    transporteur="TransCo",


    mode="Routier",


    cout_transport=18.75,


)





upsert_envoi(payload)





print("OK: envoi poussé")


