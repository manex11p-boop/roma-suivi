#!/usr/bin/env python3

"""
Petit script de DEV pour réinitialiser et insérer 2–3 lignes de démonstration.

Sécurité: Nécessite APP_ENV=dev dans l'environnement, sinon exit.

Usage (via tâches VS Code recommandées):
  - Reset & seed (3 lignes): supprime toutes les lignes puis insère 3 démos
  - Seed only: insère 3 démos sans supprimer
"""

from __future__ import annotations

import argparse
import os
import sqlite3

# Assure qu'on peut importer le package src.*
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    # Préfère la config centralisée
    from src.config import DB_PATH as CONFIG_DB_PATH
except Exception:
    CONFIG_DB_PATH = Path("data/dev/envois.db")

try:
    from src.data.local_repository import LocalRepository
except Exception as e:
    print(f"[DEV-SEED][ERROR] Impossible d'importer LocalRepository: {e}")
    raise


def ensure_dev_env() -> None:
    env = os.environ.get("APP_ENV", "").strip().lower()
    if env != "dev":
        print("[DEV-SEED][ABORT] APP_ENV doit être 'dev' pour exécuter ce script.")
        print("              Exemple: dans VS Code, la tâche définit APP_ENV=dev pour vous.")
        raise SystemExit(2)


def reset_table(db_path: Path) -> None:
    try:
        conn = sqlite3.connect(str(db_path))
        cur = conn.cursor()
        # Vérifie existence table
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='envois'")
        row = cur.fetchone()
        if not row:
            print("[DEV-SEED][WARN] Table 'envois' absente — aucune suppression effectuée.")
            conn.close()
            return
        # Compter avant
        cur.execute("SELECT COUNT(*) FROM envois")
        before = cur.fetchone()[0]
        cur.execute("DELETE FROM envois")
        conn.commit()
        print(f"[DEV-SEED] Reset: {before} ligne(s) supprimée(s)")
        try:
            cur.execute("VACUUM")
        except Exception:
            pass
    except Exception as e:
        print(f"[DEV-SEED][ERROR] Échec du reset: {e}")
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass


def ensure_schema(db_path: Path) -> None:
    """Crée la table envois si absente, avec colonnes compatibles."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    try:
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='envois'")
        exists = cur.fetchone() is not None
        if not exists:
            cur.execute(
                """
            CREATE TABLE envois (
                id TEXT PRIMARY KEY,
                -- canonique affichage
                reference TEXT,
                statut TEXT,
                type_envoi TEXT,
                description TEXT,
                expediteur TEXT,
                destinataire TEXT,
                adresse TEXT,
                date_envoi TEXT,
                date_prevue TEXT,
                -- quantités (double mapping pour compat)
                quantite_prevue REAL,
                qte_recue REAL,
                quantite_recue REAL,
                ecart REAL,
                -- réception (double mapping pour compat)
                receptionnaire TEXT,
                date_reception TEXT,
                commentaire_recep TEXT,
                etat_recep TEXT,
                commentaire_reception TEXT,
                etat_reception TEXT,
                -- transport
                poids_kg REAL,
                transporteur TEXT,
                mode_transport TEXT,
                cout_transport REAL,
                -- méta
                updated_at REAL,
                deleted_at REAL,
                synced INTEGER DEFAULT 0
            )
            """
            )
            conn.commit()
            print("[DEV-SEED] Table 'envois' créée dans", db_path)
        else:
            # Si la table existe, s'assurer des colonnes critiques attendues
            cur.execute("PRAGMA table_info(envois)")
            existing = {row[1] for row in cur.fetchall()}
            required_types = {
                # noms -> type par défaut
                "commentaire_recep": "TEXT",
                "etat_recep": "TEXT",
                "qte_recue": "REAL",
                "updated_at": "REAL",
                "reference": "TEXT",
                "ref": "TEXT",
                "reference_no": "TEXT",
                "quantite_prevue": "REAL",
            }
            for col, typ in required_types.items():
                if col not in existing:
                    try:
                        cur.execute(f"ALTER TABLE envois ADD COLUMN {col} {typ}")
                        conn.commit()
                        print(f"[DEV-SEED] Colonne ajoutée: {col} {typ}")
                    except Exception as e:
                        print(f"[DEV-SEED][WARN] Ajout de colonne {col} échoué/ign: {e}")
    finally:
        try:
            conn.close()
        except Exception:
            pass


def seed_demo_rows(repo: LocalRepository, *, count: int = 3, prefix: str = "DEMO") -> list[str]:
    today = date.today().strftime("%Y-%m-%d")
    created_ids: list[str] = []
    for i in range(1, count + 1):
        ref = f"{prefix}-{i:03d}"
        payload = {
            "reference": ref,
            "type": "Colis",
            "description": f"Données de démonstration {ref}",
            "expediteur": "Équipe DEV",
            "destinataire": "Laboratoire",
            "adresse": "123 Rue Exemple",
            "date_envoi": today,
            "qte_prevue": 10 + i,
            "statut": "En préparation",
        }
        try:
            new_id = repo.create_envoi(payload)
            print(f"[DEV-SEED][REF] inséré: id={new_id} reference={ref}")
            created_ids.append(new_id)
        except Exception as e:
            print(f"[DEV-SEED][ERROR] Insertion échouée pour {ref}: {e}")
            raise
    return created_ids


def main(argv: list[str] | None = None) -> int:
    ensure_dev_env()

    parser = argparse.ArgumentParser(description="Tiny dev seed/reset for envois")
    parser.add_argument("--reset", action="store_true", help="DELETE FROM envois avant insertion")
    parser.add_argument(
        "--count", type=int, default=3, help="Nombre de lignes à insérer (défaut: 3)"
    )
    parser.add_argument(
        "--prefix", type=str, default="DEMO", help="Préfixe des références (DEMO-001…)"
    )
    args = parser.parse_args(argv)

    db_path = Path(CONFIG_DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # Assure la présence du schéma minimal
    ensure_schema(db_path)

    if args.reset:
        reset_table(db_path)

    repo = LocalRepository(str(db_path))
    seed_demo_rows(repo, count=max(1, int(args.count)), prefix=args.prefix or "DEMO")

    # Affiche un mini-récap
    try:
        envois = repo.get_all_envois()
        refs = [e.get("reference", "") for e in envois[: min(5, len(envois))]]
        print(f"[DEV-SEED] Total envois après seed: {len(envois)} | Extraits références: {refs}")
    except Exception:
        pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
