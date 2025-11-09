# ui_text.py
"""Module pour la correction du mojibake dans les textes francais"""


def fix_mojibake(text):
    """Corrige le mojibake dans un texte francais"""
    if not isinstance(text, str):
        return text

    # Corrections mojibake principales
    corrections = {
        "Ã©": "é",
        "Ã¨": "è",
        "Ã ": "à",
        "Ã§": "ç",
        "Ã´": "ô",
        "Ã»": "û",
        "Ã¹": "ù",
        "Ãª": "ê",
        "Ã‰": "É",
        "Ã€": "À",
        "Ã‡": "Ç",
        "ÃŠ": "Ê",
        "stockÃ©": "stocké",
        "sÃ©curisÃ©": "sécurisé",
        "accÃ¨s": "accès",
        "vÃ©ritÃ©": "vérité",
        "Ã‰cart": "Écart",
        "Ã‰tat": "État",
        "prÃ©vue": "prévue",
        "reÃ§ue": "reçue",
        "CoÃ»t": "Coût",
        "DÃ©lai": "Délai",
        "QuantitÃ©": "Quantité",
        "QtÃ©": "Qté",
        "ExpÃ©diteur": "Expéditeur",
        "RÃ©ceptionnaire": "Réceptionnaire",
        "DÃ©marrage": "Démarrage",
        "EndommagÃ©": "Endommagé",
        "RefusÃ©": "Refusé",
        "rÃ©ception": "réception",
        # Patterns spécifiques trouvés
        "stockà©": "stocké",
        "à©": "é",
        "à¨": "è",
        "à ": "à",
        "chaà®ne": "chaîne",
        "à®": "î",
        "Ã¬": "ì",
        "Ã­": "í",
        "Ã¯": "ï",
        "Ã±": "ñ",
        "Ã²": "ò",
        "Ã³": "ó",
        "Ãµ": "õ",
        "Ã¶": "ö",
        "Ã¸": "ø",
        "Ãº": "ú",
        "Ã½": "ý",
        "Ã¿": "ÿ",
    }

    result = text
    for wrong, correct in corrections.items():
        result = result.replace(wrong, correct)

    return result
