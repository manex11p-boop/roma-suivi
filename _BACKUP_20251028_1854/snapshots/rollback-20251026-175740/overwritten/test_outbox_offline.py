# -*- coding: utf-8 -*-
"""
Test de la file d'attente en simulant un Ã©chec de connexion.
"""

import os
import sys
from uuid import uuid4
from unittest.mock import patch
import time
import sqlite3

OUTBOX_DB = "test_outbox.db"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _add_project_root_to_path():
    # Add the project root to the Python path
    if ROOT not in sys.path:
        sys.path.insert(0, str(ROOT))


def run_script():
    _add_project_root_to_path()
    from src.sync_supabase import upsert_envoi
    from src.outbox_sync import pending_count, process_once

    print("=" * 70)
    print("ðŸ§ª TEST OUTBOX - Simulation Ã©chec connexion")
    print("=" * 70)

    # Test 1: Simuler Ã©chec en patchant get_client
    print("\n[1/3] Simulation crÃ©ation envoi pendant panne rÃ©seau...")
    test_id = str(uuid4())
    payload = {
        "id": test_id,
        "qte_prevue": 200,
        "expediteur": "Test Offline",
        "destinataire": "Dest Test",
        "statut": "En transit",
    }

    # Patcher get_client pour simuler une erreur rÃ©seau
    with patch("src.supabase_client.get_client") as mock_client:
        mock_client.side_effect = Exception("Simulated network error")
        result = upsert_envoi(payload)

    print(f"   Result: {result}")
    print(f"   Pending count: {pending_count()}")

    if pending_count() > 0:
        print("âœ… OK - Envoi mis en file d'attente")
    else:
        print("âŒ ERREUR - Envoi non enqueuÃ©e")

    time.sleep(1)

    # Test 2: VÃ©rifier le contenu de l'outbox
    print("\n[2/3] VÃ©rification contenu outbox...")
    # Assumes roma.db is in the root of the project
    db_path = os.path.join(ROOT, "roma.db")
    if not os.path.exists(db_path):
        print(f"âŒ La base de donnÃ©es {db_path} n'existe pas.")
        return

    con = sqlite3.connect(db_path)
    cur = con.cursor()
    try:
        cur.execute(
            "SELECT id, op, payload_json, retries FROM outbox ORDER BY id DESC LIMIT 1"
        )
        row = cur.fetchone()
        if row:
            print(f"   ID: {row[0]}")
            print(f"   Operation: {row[1]}")
            print(f"   Retries: {row[3]}")
            print("âœ… OK - Item prÃ©sent dans outbox")
        else:
            print("âŒ Aucun item dans outbox")
    except sqlite3.OperationalError as e:
        print(f"âŒ Erreur SQLite: {e}")
    finally:
        con.close()

    # Test 3: Traiter l'outbox (va Ã©chouer car offline simulÃ©)
    print(
        "\n[3/3] Tentative de traitement (devrait Ã©chouer car healthcheck offline)..."
    )
    processed, status = process_once()
    print(f"   Status: {status}")
    print(f"   Items traitÃ©s: {processed}")
    print(f"   Pending aprÃ¨s: {pending_count()}")

    print("\n" + "=" * 70)
    print("ðŸ“Š RÃ‰SUMÃ‰")
    print("=" * 70)
    print(f"âœ… Test simulation Ã©chec: envoi {test_id[:8]}...")
    print(f"ðŸ“‹ Items en attente: {pending_count()}")
    print("\nðŸ’¡ Pour tester le retry automatique:")
    print("   - Lance l'UI: python -m src.main")
    print("   - Le worker tentera automatiquement de vider l'outbox")
    print("   - Si connexion OK, items seront synchronisÃ©s")
    print("=" * 70)


def setup_test_db(db_path=":memory:"):
    """Configure la base de donnÃ©es pour les tests."""
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS envois")
    c.execute(
        "CREATE TABLE envois (id INTEGER PRIMARY KEY, dest TEXT, qte INTEGER, date_envoi TEXT, status TEXT)"
    )
    conn.commit()
    return conn, c


def test_offline_enqueue():
    """Test que l'envoi est bien ajoutÃ© Ã  l'outbox en mode offline."""
    _add_project_root_to_path()
    from src.sync_supabase import upsert_envoi

    conn, c = setup_test_db()

    # Simuler un envoi
    test_id = str(uuid4())
    payload = {
        "id": test_id,
        "qte_prevue": 100,
        "expediteur": "Test Offline",
        "destinataire": "Destinataire Test",
        "statut": "En attente",
    }

    # Patcher get_client pour simuler une erreur rÃ©seau
    with patch("src.supabase_client.get_client") as mock_client:
        mock_client.side_effect = Exception("Simulated network error")
        result = upsert_envoi(payload)

    assert result is False

    # VÃ©rifier que l'envoi est dans l'outbox

    outbox_conn = sqlite3.connect(OUTBOX_DB)
    outbox_c = outbox_conn.cursor()
    outbox_c.execute("SELECT * FROM outbox")
    items = outbox_c.fetchall()
    assert len(items) == 1
    assert items[0][1] == "envois"
    assert items[0][3] == 1  # VÃ©rifie que le nombre de retries est 1

    outbox_conn.close()
    os.remove(OUTBOX_DB)


if __name__ == "__main__":
    run_script()

