




from datetime import datetime

from models import EnvoiPayload
from sync.envois_sync import upsert_envoi


ref = "SITEA-" + datetime.utcnow().strftime("%Y%m%d-%H%M%S")





try:





    upsert_envoi(


        EnvoiPayload(


            reference=ref,


            site_code="SITEA",


            type="Pièces",


            qte_prevue=1,


            statut="envoyé",


        )


    )





    print("✅ Envoi upserté:", ref)





except Exception as e:





    print("❌ Échec upsert:", e)


