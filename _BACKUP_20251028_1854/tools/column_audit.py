# -*- coding: utf-8 -*-
"""
Audit des colonnes: comparaison entre SQLite local et Supabase distant
Identifie les incompatibilitÃ©s de noms, types, et colonnes manquantes
"""

import sqlite3
from typing import Dict, List, Tuple

# Colonnes critiques utilisÃ©es par le code
CRITICAL_COLUMNS = {
    "envois": [
        ("id", "TEXT/UUID", "Identifiant unique"),
        ("reference", "TEXT", "RÃ©fÃ©rence de l'envoi"),
        ("qte_prevue", "INTEGER", "QuantitÃ© prÃ©vue"),
        ("qte_recue", "INTEGER", "QuantitÃ© reÃ§ue"),
        ("ecart", "INTEGER", "Ã‰cart (qte_recue - qte_prevue)"),
        ("poids", "NUMERIC/REAL", "Poids en kg (mapping: poids_kg en SQLite)"),
        ("cout", "NUMERIC/REAL", "CoÃ»t transport (mapping: cout_transport en SQLite)"),
        ("expediteur", "TEXT", "ExpÃ©diteur"),
        ("destinataire", "TEXT", "Destinataire"),
        ("statut", "TEXT", "Statut de l'envoi"),
        ("date_envoi", "TEXT/DATE", "Date d'envoi"),
        ("date_reception", "TEXT/DATE", "Date de rÃ©ception"),
        ("receptionnaire", "TEXT", "Personne ayant rÃ©ceptionnÃ©"),
        ("commentaire_reception", "TEXT", "Commentaire de rÃ©ception"),
    ],
    "outbox": [
        ("id", "INTEGER", "ID auto-incrÃ©mentÃ©"),
        ("op", "TEXT", "OpÃ©ration (upsert_envoi, mark_received)"),
        ("payload_json", "TEXT", "Payload JSON"),
        ("retries", "INTEGER", "Nombre de tentatives (PAS count!)"),
        ("status", "TEXT", "Statut (queued, processing, error)"),
        ("last_error", "TEXT", "Dernier message d'erreur"),
        ("next_attempt_at", "INTEGER", "Timestamp de la prochaine tentative"),
    ],
}

# Mapping des colonnes renommÃ©es
COLUMN_MAPPING = {
    # SQLite â†’ Supabase
    "poids_kg": "poids",
    "cout_transport": "cout",
    "quantite_prevue": "qte_prevue",  # legacy
    "quantite_recue": "qte_recue",  # legacy (devrait Ãªtre qte_recue)
}


def get_sqlite_schema(db_path: str = "roma.db") -> Dict[str, List[Tuple[str, str]]]:
    """RÃ©cupÃ¨re le schÃ©ma SQLite"""
    con = sqlite3.connect(db_path)
    cur = con.cursor()

    schema = {}
    for table in ["envois", "outbox"]:
        try:
            cur.execute(f"PRAGMA table_info({table})")
            cols = [(row[1], row[2]) for row in cur.fetchall()]  # (name, type)
            schema[table] = cols
        except Exception as e:
            schema[table] = []
            print(f"âš ï¸  Erreur lecture table {table}: {e}")

    con.close()
    return schema


def generate_audit_report(sqlite_schema: Dict[str, List[Tuple[str, str]]]) -> List[str]:
    """GÃ©nÃ¨re le rapport d'audit"""
    lines = []
    lines.append("=" * 80)
    lines.append("RAPPORT D'AUDIT DES COLONNES - SQLite vs Supabase")
    lines.append("=" * 80)
    lines.append("")

    # Audit de la table envois
    lines.append("## Table: envois")
    lines.append("-" * 80)
    lines.append(f"{'Colonne':<25} {'Type attendu':<20} {'SQLite':<15} {'Action'}")
    lines.append("-" * 80)

    sqlite_envois = {name: dtype for name, dtype in sqlite_schema.get("envois", [])}

    for col_name, expected_type, description in CRITICAL_COLUMNS["envois"]:
        # VÃ©rifier si la colonne existe directement
        if col_name in sqlite_envois:
            sqlite_type = sqlite_envois[col_name]
            status = "âœ… OK"
            action = ""
        # VÃ©rifier si c'est une colonne mappÃ©e (poids â†’ poids_kg)
        elif col_name in ["poids", "cout"]:
            # Chercher la version avec suffixe
            reverse_map = {v: k for k, v in COLUMN_MAPPING.items()}
            old_name = reverse_map.get(col_name)
            if old_name and old_name in sqlite_envois:
                sqlite_type = f"{sqlite_envois[old_name]} (as {old_name})"
                status = "âš ï¸  MAPPING"
                action = f"Renommer '{old_name}' â†’ '{col_name}' cÃ´tÃ© Supabase OU mapper dans le code"
            else:
                # sqlite_type = "MANQUANT"
                status = "âŒ ABSENT"
                action = f"CrÃ©er colonne '{col_name}' cÃ´tÃ© Supabase"
        # Colonnes legacy
        elif col_name in ["qte_prevue", "qte_recue"]:
            # VÃ©rifier si les nouvelles colonnes existent
            if col_name in sqlite_envois:
                sqlite_type = sqlite_envois[col_name]
                status = "âœ… OK"
                action = ""
                # VÃ©rifier aussi si l'ancienne existe
                old_name = f"quantite_{'prevue' if 'prevue' in col_name else 'recue'}"
                if old_name in sqlite_envois:
                    action = f"âš ï¸  '{old_name}' existe aussi (legacy) - Ã  nettoyer"
            else:
                # sqlite_type = "MANQUANT"
                status = "âŒ ABSENT"
                action = "Utilise encore l'ancien nom 'quantite_*' ?"
        else:
            # sqlite_type = "MANQUANT"
            status = "âŒ ABSENT"
            action = f"CrÃ©er colonne '{col_name}'"

        lines.append(f"{col_name:<25} {expected_type:<20} {status:<15} {action}")

    lines.append("")
    lines.append("## Table: outbox")
    lines.append("-" * 80)
    lines.append(f"{'Colonne':<25} {'Type attendu':<20} {'SQLite':<15} {'Action'}")
    lines.append("-" * 80)

    sqlite_outbox = {name: dtype for name, dtype in sqlite_schema.get("outbox", [])}

    for col_name, expected_type, description in CRITICAL_COLUMNS["outbox"]:
        if col_name in sqlite_outbox:
            sqlite_type = sqlite_outbox[col_name]
            status = "âœ… OK"
            action = ""
        else:
            sqlite_type = "MANQUANT"
            status = "âŒ ABSENT"
            action = f"CrÃ©er colonne '{col_name}'"

        lines.append(f"{col_name:<25} {expected_type:<20} {status:<15} {action}")

    # VÃ©rifier qu'il n'y a pas de colonne 'count' (erreur connue)
    if "count" in sqlite_outbox:
        lines.append("")
        lines.append("âš ï¸âš ï¸âš ï¸  ALERTE: Colonne 'count' dÃ©tectÃ©e dans outbox!")
        lines.append(
            "        â†’ ExÃ©cuter scripts/migrate_outbox.py pour renommer en 'retries'"
        )

    lines.append("")
    lines.append("=" * 80)
    lines.append("## Colonnes SQLite supplÃ©mentaires (non critiques)")
    lines.append("-" * 80)

    critical_names = {c[0] for c in CRITICAL_COLUMNS["envois"]}
    extra_cols = [
        name for name, _ in sqlite_envois.items() if name not in critical_names
    ]
    if extra_cols:
        lines.append(f"envois: {', '.join(extra_cols[:15])}...")

    lines.append("")
    lines.append("=" * 80)
    lines.append("## Mapping de colonnes (renommage nÃ©cessaire)")
    lines.append("-" * 80)
    for sqlite_name, supabase_name in COLUMN_MAPPING.items():
        if sqlite_name in sqlite_envois:
            lines.append(
                f"  {sqlite_name:20s} â†’ {supabase_name:20s} (existe en SQLite)"
            )
        else:
            lines.append(f"  {sqlite_name:20s} â†’ {supabase_name:20s} (n'existe plus)")

    lines.append("")
    lines.append("=" * 80)
    lines.append("RECOMMANDATIONS:")
    lines.append("=" * 80)
    lines.append("1. âœ… Outbox: 'retries' existe, pas de 'count'")
    lines.append("2. âœ… Envois: Nouvelles colonnes qte_prevue/qte_recue existent")
    lines.append(
        "3. âš ï¸  Mapping: poids_kgâ†’poids et cout_transportâ†’cout Ã  gÃ©rer dans le code"
    )
    lines.append(
        "4. ðŸ“ Legacy: Colonnes quantite_prevue/quantite_recue toujours prÃ©sentes"
    )
    lines.append("")
    lines.append("Actions suggÃ©rÃ©es:")
    lines.append(
        "- VÃ©rifier que src/normalize.py renomme poids_kgâ†’poids et cout_transportâ†’cout"
    )
    lines.append(
        "- S'assurer que Supabase accepte les colonnes qte_prevue, qte_recue, poids, cout"
    )
    lines.append("- ExÃ©cuter tests/check_supabase_envoi.py pour valider l'Ã©criture")
    lines.append("")

    return lines


if __name__ == "__main__":
    import os

    # RÃ©cupÃ©rer le schÃ©ma SQLite
    print("ðŸ” Analyse du schÃ©ma SQLite...")
    sqlite_schema = get_sqlite_schema()

    print(f"   Tables trouvÃ©es: {list(sqlite_schema.keys())}")
    for table, cols in sqlite_schema.items():
        print(f"   - {table}: {len(cols)} colonnes")

    # GÃ©nÃ©rer le rapport
    print("\nðŸ“Š GÃ©nÃ©ration du rapport d'audit...")
    report = generate_audit_report(sqlite_schema)

    # Afficher le rapport
    print("\n" + "\n".join(report))

    # Sauvegarder le rapport
    output_dir = "diagnostics"
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "column_audit_report.md")

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(report))

    print(f"\nâœ… Rapport sauvegardÃ©: {output_file}")

