# normalizers.py


from typing import Any, Dict


# mapping d'anciens noms -> nom canonique


LEGACY_MAP = {
    "qte_prev": "quantite_prevue",
    "qte_prevu": "quantite_prevue",
    "qte_prevue": "quantite_prevue",
    "qte_recep": "quantite_receptionnee",
    "qte_recue": "quantite_receptionnee",
    "quantite_recue": "quantite_receptionnee",  # Map new column name to canonical UI name
    "qte_receptionnee": "quantite_receptionnee",
    "poids": "poids_kg",
    "cout": "cout_transport",
}


CANON_KEYS = {
    "quantite_prevue",
    "quantite_receptionnee",
    "ecart",
    "poids_kg",
    "cout_transport",
    "date_envoi",
    "date_reception",
    "date_prevue",
    "statut",
}


def normalize_row(row: Dict[str, Any]) -> Dict[str, Any]:
    """Retourne une vue normalisée : toutes les clés canoniques sont présentes si possible.



    N'échoue jamais : KeyError interdit.



    """

    if row is None:

        return {}

    out = dict(row)  # copie

    # Remap simple

    for old, new in LEGACY_MAP.items():

        if old in out and new not in out:

            out[new] = out[old]

    # Mapping pour les colonnes avec alias (type vs type_envoi)
    if "type" in out and "type_envoi" not in out:
        out["type_envoi"] = out["type"]
    if "type_envoi" in out and "type" not in out:
        out["type"] = out["type_envoi"]

    # Valeurs numériques sûres

    def _to_float(x, default=0.0):
        """Convert to float, preserving None if x is None"""
        try:
            if x is None:
                return None  # Preserve None instead of converting to default
            if x == "":
                return default
            return float(x)
        except Exception as e:
            import logging

            logging.getLogger(__name__).debug(
                "[normalizers] _to_float failed for %r: %s, returning default=%r", x, e, default
            )
            return default

    if "quantite_prevue" in out:
        out["quantite_prevue"] = _to_float(out.get("quantite_prevue"), None)

    if "quantite_receptionnee" in out:

        out["quantite_receptionnee"] = _to_float(out.get("quantite_receptionnee"), 0.0)

    if "poids_kg" in out:

        out["poids_kg"] = _to_float(out.get("poids_kg"), 0.0)

    if "cout_transport" in out:

        out["cout_transport"] = _to_float(out.get("cout_transport"), 0.0)

    # Ecart si absent

    if "ecart" not in out:
        qp = out.get("quantite_prevue")
        qr = out.get("quantite_receptionnee")

        # Only calculate if both values are not None
        if qp is not None and qr is not None:
            try:
                out["ecart"] = float(qr) - float(qp)
            except Exception as e:
                import logging

                logging.getLogger(__name__).debug(
                    "[normalizers] ecart calculation failed: qr=%r qp=%r err=%s", qr, qp, e
                )
                out["ecart"] = 0.0
        else:
            out["ecart"] = 0.0

    return out


def safe_get_float(row: Dict[str, Any], key: str, default: float = 0.0) -> float:
    """Accès sécurisé à une valeur float normalisée"""

    normalized = normalize_row(row)

    return normalized.get(key, default)


def safe_get_int(row: Dict[str, Any], key: str, default: int = 0) -> int:
    """Accès sécurisé à une valeur int normalisée"""

    normalized = normalize_row(row)

    try:

        return int(normalized.get(key, default))

    except (ValueError, TypeError):

        return default
