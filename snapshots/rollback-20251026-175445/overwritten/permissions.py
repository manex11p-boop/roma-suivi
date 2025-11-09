







def can_create_user_level(current_level: int, new_level: int) -> bool:


    """





    Và©rifie les droits de crà©ation d'utilisateur selon le niveau hià©rarchique :





    1=admin, 2=dir, 3=cad, 4=ope





    """





    if current_level in (1, 2):  # admin ou directeur





        return True





    if current_level == 3 and new_level == 4:  # cadre †’ peut crà©er opà©rateur





        return True





    return False








# --- Shipment action permissions -------------------------------------------





# Sensitive status values that always require admin for some actions





ADMIN_ONLY_STATUTS = {"Action requise", "Non conforme"}








def requires_admin_for_record(record: dict, action: str) -> bool:


    """





    Decide if the given action requires admin based on the current record values.











    action ˆˆ {"receive", "edit_after_reception", "close", ...}











    Rules:





    - Initial reception (receive): never admin-only





    - Edits after a reception exists: admin-only when ecart != 0 or status is sensitive





    - Close: free if En attente/Nouveau; admin-only if current status is sensitive





    - Default: not admin-only





    """





    try:





        statut = str(record.get("statut") or "").strip()





        dt_recv = record.get("date_reception")  # None/empty if not yet received





        try:





            ecart = float(str(record.get("ecart", 0)).replace(",", ".") or 0)





        except Exception:





            ecart = 0.0





        if action == "receive":





            return False





        if action == "edit_after_reception":





            has_reception = dt_recv not in (None, "", 0)





            return has_reception and (ecart != 0 or statut in ADMIN_ONLY_STATUTS)





        if action == "close":





            return statut in ADMIN_ONLY_STATUTS





        return False





    except Exception:





        return False


