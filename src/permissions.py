def can_create_user_level(current_level: int, new_level: int) -> bool:
    """
    Vérifie les droits de création d'utilisateur selon le niveau hiérarchique :
    1=admin, 2=dir, 3=cad, 4=ope
    """
    if current_level in (1, 2):  # admin ou directeur
        return True
    if current_level == 3 and new_level == 4:  # cadre → peut créer opérateur
        return True
    return False
