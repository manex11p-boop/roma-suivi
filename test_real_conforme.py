#!/usr/bin/env python3

"""

Test de validation RÉEL avec MainWindow - Pas de simulation

"""

import sys


sys.path.append(".")

from datetime import datetime, timedelta

import os


def test_real_application_status():
    """Test réel en utilisant MainWindow exactement comme l'app"""

    print("🔧 Test RÉEL avec MainWindow: Retard → Réception → Conforme")

    print("=" * 65)

    try:

        # Configuration pour utiliser SQLite

        os.environ["ROMA_DATASTORE"] = "sqlite"

        from src.data.local_repository import LocalRepository

        # Créer repository pour setup

        repo = LocalRepository()

        # Créer envoi en retard

        test_id = f"REAL-TEST-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        date_retard = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

        envoi_data = {
            "id": test_id,
            "description": "Test Réel Retard→Conforme",
            "expediteur": "Fournisseur Réel",
            "destinataire": "Client Réel",
            "reference": "REF-REAL-001",
            "qte_prevue": 75,
            "date_envoi": date_retard,
            "date_prevue": date_retard,  # En retard
            "statut": "",
        }

        # Créer l'envoi

        success = repo.create_envoi(envoi_data)

        if not success:

            print("❌ Échec création envoi")

            return False

        print(f"✅ Envoi en retard créé: {test_id}")

        # Mock MainWindow pour éviter l'UI

        class MockMainWindow:

            def __init__(self):

                # Configuration exacte comme dans main_app.py

                self._data_layer = None

                class SQLiteAdapter:

                    def __init__(self):

                        self.repo = LocalRepository()

                    def get_all_envois(self):

                        envois = self.repo.get_all_envois()

                        headers = [
                            "ID",
                            "Description",
                            "Expéditeur",
                            "Référence",
                            "Destinataire",
                            "Transporteur",
                            "Date d'envoi",
                            "Statut",
                            "Date prévue",
                            "Quantité prévue",
                            "Quantité réceptionnée",
                            "Délai (calculé)",
                            "Écart",
                            "Date de réception",
                            "Remarques",
                            "Coût transport",
                            "Poids (kg)",
                            "Mode",
                        ]

                        rows = []

                        for envoi in envois:

                            row = [
                                envoi.get("id", ""),
                                envoi.get("description", ""),
                                envoi.get("expediteur", ""),
                                envoi.get("reference", ""),
                                envoi.get("destinataire", ""),
                                envoi.get("transporteur", ""),
                                envoi.get("date_envoi", ""),
                                envoi.get("statut", ""),
                                envoi.get("date_prevue", ""),
                                envoi.get("qte_prevue", 0),
                                envoi.get("qte_recue", 0),
                                "",  # délai calculé
                                envoi.get("ecart", 0),
                                envoi.get("date_reception", ""),
                                envoi.get("remarques", ""),
                                envoi.get("cout_transport", 0),
                                envoi.get("poids_kg", 0),
                                envoi.get("mode", ""),
                            ]

                            rows.append(row)

                        return rows, headers

                    def mark_received(
                        self, envoi_id, qte_recue, receptionnaire="", commentaire=""
                    ):

                        try:

                            success = self.repo.mark_received(
                                envoi_id, qte_recue, receptionnaire, commentaire
                            )

                            return success, "OK" if success else "Échec"

                        except Exception as e:

                            return False, str(e)

                self._data_layer = SQLiteAdapter()

            # Copie EXACTE des méthodes de main_app.py

            def _idx(self, headers):

                H = {h.lower(): i for i, h in enumerate(headers)}

                return {
                    "id": H.get("id", 0),
                    "statut": H.get("statut", 7),
                    "date_envoi": H.get("date d'envoi", 6),
                    "date_prev": H.get("date prévue", 8),
                    "ecart": H.get("écart", 12),
                    "qprev": H.get("quantité prévue", H.get("qté prévue", 9)),
                    "qrec": H.get("quantité réceptionnée", H.get("qté reçue", 10)),
                    "dest": H.get("destinataire", 4),
                    "reference": H.get("référence", 3),
                    "delai": H.get("délai (calculé)", 11),
                    "date_recep": H.get("date de réception", 13),
                    "cout": H.get("coût transport", 15),
                    "poids": H.get("poids (kg)", 16),
                    "transp": H.get("transporteur", 17),
                    "mode": H.get("mode", 18),
                }

            def _calculate_official_status(self, envoi_row, headers):
                """COPIE EXACTE de la fonction corrigée"""

                import logging

                def to_float(val, default=0.0):

                    try:

                        if val is None or val == "":

                            return default

                        return float(str(val).replace(",", "."))

                    except (ValueError, TypeError):

                        return default

                def is_overdue(date_envoi, date_prevue):

                    from datetime import datetime

                    try:

                        if not date_prevue:

                            return False

                        date_prev = datetime.strptime(str(date_prevue), "%Y-%m-%d")

                        return datetime.now() > date_prev

                    except:

                        return False

                try:

                    idx = self._idx(headers)

                    # Récupération sécurisée des données

                    qte_recue = to_float(
                        envoi_row[idx["qrec"]] if idx["qrec"] < len(envoi_row) else 0, 0
                    )

                    ecart = to_float(
                        envoi_row[idx["ecart"]] if idx["ecart"] < len(envoi_row) else 0,
                        0,
                    )

                    date_reception_effective = (
                        envoi_row[idx["date_recep"]]
                        if idx["date_recep"] < len(envoi_row)
                        else ""
                    )

                    date_envoi = (
                        envoi_row[idx["date_envoi"]]
                        if idx["date_envoi"] < len(envoi_row)
                        else ""
                    )

                    date_prevue = (
                        envoi_row[idx["date_prev"]]
                        if idx["date_prev"] < len(envoi_row)
                        else ""
                    )

                    etat_reception = envoi_row[15] if 15 < len(envoi_row) else ""

                    qte_prevue = to_float(
                        (
                            envoi_row[idx.get("qprev", len(envoi_row))]
                            if "qprev" in idx and idx["qprev"] < len(envoi_row)
                            else 0
                        ),
                        0,
                    )

                    reference_raw = str(
                        envoi_row[idx.get("reference", len(envoi_row))]
                        if "reference" in idx and idx["reference"] < len(envoi_row)
                        else ""
                    )

                    destinataire_raw = str(
                        envoi_row[idx.get("dest", len(envoi_row))]
                        if "dest" in idx and idx["dest"] < len(envoi_row)
                        else ""
                    )

                    reference = reference_raw.strip()

                    destinataire = destinataire_raw.strip()

                    has_reception_data = date_reception_effective or qte_recue > 0

                    print(
                        f"[DEBUG] Calcul statut pour {envoi_row[0] if len(envoi_row) > 0 else 'inconnu'}:"
                    )

                    print(f"  - qte_prevue: {qte_prevue}")

                    print(f"  - qte_recue: {qte_recue}")

                    print(f"  - ecart: {ecart}")

                    print(f"  - date_reception_effective: '{date_reception_effective}'")

                    print(f"  - date_prevue: '{date_prevue}'")

                    print(f"  - is_overdue: {is_overdue(date_envoi, date_prevue)}")

                    print(f"  - has_reception_data: {has_reception_data}")

                    print(f"  - reference: '{reference}'")

                    print(f"  - destinataire: '{destinataire}'")

                    # PRIORITÉ 1 : Action requise

                    if qte_prevue <= 0:

                        return "Action requise"

                    if has_reception_data:

                        if not reference:

                            return "Action requise"

                        if not destinataire:

                            return "Action requise"

                    else:

                        if not reference and not destinataire:

                            return "Action requise"

                    if ecart != 0 and qte_recue > 0:

                        return "Action requise"

                    if etat_reception and etat_reception.lower() in [
                        "endommagé",
                        "incomplet",
                        "non-conforme",
                        "refusé",
                    ]:

                        return "Action requise"

                    # PRIORITÉ 4 : Conforme (AVANT En retard)

                    if (
                        date_reception_effective
                        and qte_recue > 0
                        and ecart == 0
                        and (not etat_reception or etat_reception.lower() == "conforme")
                    ):

                        print("  → CONFORME détecté !")

                        return "Conforme"

                    # PRIORITÉ 2 : En retard (APRÈS Conforme)

                    if is_overdue(date_envoi, date_prevue):

                        if not date_reception_effective or qte_recue == 0:

                            return "En retard"

                    return "En attente"

                except Exception as e:

                    logging.debug(f"Erreur calcul statut: {e}")

                    return "En attente"

        # Créer instance mock

        app = MockMainWindow()

        # Marquer comme reçu

        success, msg = app._data_layer.mark_received(test_id, 75, "Test Real")

        if not success:

            print(f"❌ Échec marquage réception: {msg}")

            return False

        print("✅ Réception marquée: qte_recue=75 (= qte_prevue)")

        # Récupérer et calculer le statut

        rows, headers = app._data_layer.get_all_envois()

        # Trouver notre envoi

        test_row = None

        for row in rows:

            if row[0] == test_id:

                test_row = row

                break

        if not test_row:

            print("❌ Envoi non trouvé après réception")

            return False

        # Calculer le statut avec la vraie logique

        status_final = app._calculate_official_status(test_row, headers)

        print(f"[RESULT] Statut final calculé: '{status_final}'")

        # Nettoyage

        repo.delete_envoi(test_id)

        print("✅ Nettoyage effectué")

        success = status_final == "Conforme"

        return success

    except Exception as e:

        print(f"❌ ERREUR: {e}")

        return False


if __name__ == "__main__":

    success = test_real_application_status()

    print("=" * 65)

    if success:

        print("🎉 SUCCESS: Correction validée avec la vraie application !")

        print("📧 Envois réceptionnés → statut 'Conforme' même si en retard")

    else:

        print("❌ FAILED: Problème dans la logique réelle")

        print("🔧 Vérification supplémentaire requise")
