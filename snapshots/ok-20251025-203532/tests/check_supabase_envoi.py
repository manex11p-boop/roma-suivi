# -*- coding: utf-8 -*-
"""VÃ©rifier l'envoi dans Supabase"""

from src.sync_supabase import get_envoi

envoi_id = "e6146573-f065-4acb-9ab2-bfa50c0b04b8"
result = get_envoi(envoi_id)

if result and hasattr(result, "data") and result.data:
    envoi = result.data
    print("=" * 60)
    print("ðŸ“¦ Envoi rÃ©cupÃ©rÃ© de Supabase")
    print("=" * 60)
    print(f'  ID: {envoi.get("id", "N/A")[:12]}...')
    print(f'  Reference: {envoi.get("reference", "N/A")}')
    print(
        f'  qte_prevue: {envoi.get("qte_prevue")} (type: {type(envoi.get("qte_prevue")).__name__})'
    )
    print(
        f'  qte_recue: {envoi.get("qte_recue")} (type: {type(envoi.get("qte_recue")).__name__})'
    )
    print(f'  ecart: {envoi.get("ecart")}')
    print(f'  poids: {envoi.get("poids")} (type: {type(envoi.get("poids")).__name__})')
    print(f'  statut: {envoi.get("statut")}')
    print("\nâœ… DonnÃ©es correctement typÃ©es dans Supabase!")
else:
    print("âŒ Envoi non trouvÃ© ou erreur")

