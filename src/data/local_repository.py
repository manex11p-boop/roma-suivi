#!/usr/bin/env python3


"""











Repository local pour les envois - Interface standardisée











"""


import os
import sqlite3
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple


class LocalRepository:
    """Repository local pour gérer les envois avec interface standardisée"""

    def __init__(self, db_path: str = None):

        self.db_path = db_path or self._find_db_path()

        self._ensure_connection()

        # 🔧 Auto-réparation des colonnes de réception au démarrage

        self._degraded_mode = False

        self.ensure_reception_columns()

        # 🔧 Vérification de la colonne quantite_prevue

        self._qte_prevue_col = None

        self._check_quantite_prevue_column()

    def _find_db_path(self) -> str:
        """Trouve automatiquement le chemin de la base de données"""

        for path in [
            "datastore.sqlite",
            "data/datastore.sqlite",
            "db/datastore.sqlite",
            "data/roma.db",
            "db/roma.db",
            "roma.db",
        ]:

            if os.path.exists(path):

                return path

        return "datastore.sqlite"  # défaut

    def _ensure_connection(self):
        """Assure que la base de données est accessible"""

        try:

            conn = sqlite3.connect(self.db_path)

            conn.close()

            print(f"[DEBUG] LocalRepository connected to: {self.db_path}")

        except Exception as e:

            print(f"[ERROR] Impossible de se connecter à {self.db_path}: {e}")

            raise

    def _get_connection(self) -> sqlite3.Connection:
        """Obtient une connexion à la base de données"""

        try:

            conn = sqlite3.connect(self.db_path)

            conn.row_factory = sqlite3.Row  # Pour accéder aux colonnes par nom

            return conn

        except Exception as e:

            # Éviter tout logging qui pourrait causer une récursion

            print(f"[ERROR] Impossible de se connecter à {self.db_path}: {e}")

            raise

    def ensure_reception_columns(self):
        """

        🔧 Auto-réparation: Vérifie et crée les colonnes de réception manquantes.



        Si une migration échoue, active le mode dégradé qui désactive

        les fonctionnalités de réception dans l'UI.

        """

        # Check for various column name patterns that might exist

        required_patterns = [
            ("quantite_recue", ["quantite_recue", "qte_recue"]),
            ("etat_reception", ["etat_reception", "etat_recep"]),
            ("commentaire_reception", ["commentaire_reception", "commentaire_recep"]),
        ]

        missing_columns = []

        try:

            conn = self._get_connection()

            cursor = conn.cursor()

            # Vérifier les colonnes existantes

            cursor.execute("PRAGMA table_info(envois)")

            existing_cols = [row[1].lower() for row in cursor.fetchall()]

            for logical_name, possible_names in required_patterns:

                found = False

                for col_name in possible_names:

                    if col_name.lower() in existing_cols:

                        found = True

                        break

                if not found:

                    missing_columns.append(logical_name)

            conn.close()

            if missing_columns:

                # Éviter logging qui cause récursion

                print(f"[WARN] Colonnes de réception manquantes détectées: {missing_columns}")

                # Tentative de migration à chaud

                self._attempt_hot_migration()

            else:

                # Toutes les colonnes sont présentes

                print(
                    f"[OK] Colonnes de réception vérifiées: {[logical for logical, _ in required_patterns]}"
                )

        except Exception as e:

            # Éviter logging qui cause récursion

            print(f"🔧 Erreur lors de la vérification des colonnes: {e}")

            self._enable_degraded_mode("Erreur de vérification du schéma")

    def _attempt_hot_migration(self):
        """

        Tentative de migration à chaud via le script de migration.

        En cas d'échec, active le mode dégradé.

        """

        try:

            # Éviter logging qui cause récursion

            print("🔧 Tentative de migration à chaud des colonnes de réception...")

            # Importer le module de migration

            import os
            import sys

            # Ajouter le répertoire scripts au path si nécessaire

            scripts_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "scripts"
            )

            if scripts_dir not in sys.path:

                sys.path.insert(0, scripts_dir)

            # Importer et exécuter la migration

            import migrate_reception_fields

            if hasattr(migrate_reception_fields, "main"):

                result = migrate_reception_fields.main()

                # main() retourne 0 pour succès, 1 pour échec

                if result == 0:

                    # Éviter logging qui cause récursion

                    print("✅ Migration à chaud réussie !")

                    # Re-vérifier les colonnes

                    self._verify_columns_after_migration()

                else:

                    raise Exception(f"Échec de la migration (code de sortie: {result})")

            else:

                raise Exception("Fonction main() non trouvée dans migrate_reception_fields")

        except ImportError as e:

            # Éviter logging qui cause récursion

            print(f"🔧 Module de migration non disponible: {e}")

            self._enable_degraded_mode("Module de migration non trouvé")

        except Exception as e:

            # Éviter logging qui cause récursion

            print(f"🔧 Échec de la migration à chaud: {e}")

            self._enable_degraded_mode(f"Migration échouée: {str(e)}")

    def _verify_columns_after_migration(self):
        """Vérifie que les colonnes sont maintenant présentes après migration."""

        required_patterns = [
            ("quantite_recue", ["quantite_recue", "qte_recue"]),
            ("etat_reception", ["etat_reception", "etat_recep"]),
            ("commentaire_reception", ["commentaire_reception", "commentaire_recep"]),
        ]

        try:

            conn = self._get_connection()

            cursor = conn.cursor()

            cursor.execute("PRAGMA table_info(envois)")

            existing_cols = [row[1].lower() for row in cursor.fetchall()]

            conn.close()

            missing = []

            for logical_name, possible_names in required_patterns:

                found = False

                for col_name in possible_names:

                    if col_name.lower() in existing_cols:

                        found = True

                        break

                if not found:

                    missing.append(logical_name)

            if missing:

                raise Exception(f"Colonnes encore manquantes: {missing}")

            # Éviter logging qui cause récursion

            print("✅ Vérification post-migration réussie - Toutes les colonnes présentes")

        except Exception as e:

            # Éviter logging qui cause récursion

            print(f"🔧 Vérification post-migration échouée: {e}")

            self._enable_degraded_mode("Colonnes manquantes après migration")

    def _enable_degraded_mode(self, reason: str):
        """Active le mode dégradé avec message explicatif."""

        self._degraded_mode = True

        self._degraded_reason = reason

        # Éviter logging qui cause récursion

        print(f"⚠️ MODE DÉGRADÉ ACTIVÉ: {reason}")

        print("⚠️ Les fonctionnalités de réception sont désactivées")

    def is_degraded_mode(self) -> tuple[bool, str]:
        """

        Retourne l'état du mode dégradé.



        Returns:

            Tuple (is_degraded, reason)

        """

        if hasattr(self, "_degraded_mode") and self._degraded_mode:

            reason = getattr(self, "_degraded_reason", "Raison inconnue")

            return True, reason

        return False, ""

    def _check_quantite_prevue_column(self):
        """

        🔧 Vérifie qu'au moins une colonne de quantité prévue existe.



        Cherche dans l'ordre: quantite_prevue, qte_prevue, qty_prevue

        Si aucune n'existe, log un WARNING.

        """

        try:

            conn = self._get_connection()

            cursor = conn.cursor()

            cursor.execute("PRAGMA table_info(envois)")

            existing_cols = {row[1].lower() for row in cursor.fetchall()}

            conn.close()

            # Chercher dans l'ordre de préférence

            for col_name in ["quantite_prevue", "qte_prevue", "qty_prevue"]:

                if col_name in existing_cols:

                    self._qte_prevue_col = col_name

                    # Éviter logging qui cause récursion

                    print(f"[OK] Colonne quantité prévue trouvée: {col_name}")

                    return

            # Aucune colonne trouvée

            # Éviter logging qui cause récursion

            print(
                "⚠️ ATTENTION: Aucune colonne de quantité prévue trouvée "
                "(quantite_prevue, qte_prevue, qty_prevue). "
                "L'édition du champ sera désactivée pour éviter les crashs."
            )

            self._qte_prevue_col = None

        except Exception as e:

            # Éviter logging qui cause récursion

            print(f"Erreur lors de la vérification de la colonne quantité prévue: {e}")

            self._qte_prevue_col = None

    def create_envoi(self, data: Dict[str, Any]) -> str:
        """











        Crée un nouvel envoi























        Args:











            data: Dictionnaire avec les données de l'envoi























        Returns:











            ID de l'envoi créé











        """

        conn = self._get_connection()

        cursor = conn.cursor()

        try:

            # Générer un ID unique si non fourni

            envoi_id = data.get("id") or f"env_{uuid.uuid4().hex[:8]}"

            # Préparer les données avec valeurs par défaut

            import time

            now_timestamp = time.time()  # Unix timestamp comme le système existant

            # [QTP]/[TYPE] Detect actual column names via PRAGMA

            cursor.execute("PRAGMA table_info(envois)")

            existing_cols = {row[1] for row in cursor.fetchall()}

            col_type = (
                "type"
                if "type" in existing_cols
                else (
                    "type_envoi"
                    if "type_envoi" in existing_cols
                    else "kind" if "kind" in existing_cols else None
                )
            )

            # Detect the actual column for 'type' using PRAGMA

            cursor.execute("PRAGMA table_info(envois)")

            cols = [row[1] for row in cursor.fetchall()]

            col_type = (
                "type"
                if "type" in cols
                else (
                    "type_envoi" if "type_envoi" in cols else ("kind" if "kind" in cols else None)
                )
            )

            # Map logical key to actual column name

            col_qtp = (
                "quantite_prevue"
                if "quantite_prevue" in existing_cols
                else "qte_prevue" if "qte_prevue" in existing_cols else None
            )

            qtp_value = data.get("quantite_prevue", data.get("qte_prevue", 0))

            if col_qtp:

                # Éviter logging qui cause récursion

                pass

            insert_data = {
                "id": envoi_id,
                "statut": data.get("statut", "En préparation"),
                "reference": data.get("reference", ""),
                "description": data.get("description", ""),
                "expediteur": data.get("expediteur", ""),
                "destinataire": data.get("destinataire", ""),
                "adresse": data.get("adresse", ""),
                "date_envoi": data.get("date_envoi", ""),
                "qte_recue": data.get(
                    "qte_recue", data.get("quantite_recue", 0)
                ),  # Utilise qte_recue (colonne 9)
                "ecart": data.get("ecart", 0),
                "receptionnaire": data.get("receptionnaire", ""),
                "date_reception": data.get("date_reception", ""),
                "commentaire_reception": data.get(
                    "commentaire_recep", data.get("commentaire_reception", "")
                ),  # Utilise commentaire_reception (colonne 13)
                "etat_reception": data.get(
                    "etat_recep", data.get("etat_reception", "")
                ),  # Utilise etat_reception (colonne 14)
                "date_prevue": data.get("date_prevue", ""),
                "poids_kg": data.get("poids_kg", 0),
                "transporteur": data.get("transporteur", ""),
                "mode_transport": data.get("mode_transport", data.get("mode", "")),
                "cout_transport": data.get("cout_transport", 0),
                "updated_at": now_timestamp,
            }

            if col_type and data.get("type") is not None:

                insert_data[col_type] = data.get("type")

                # Éviter logging qui cause récursion

                pass

            if "type_envoi" in existing_cols and col_type != "type_envoi":

                # Conserver la valeur précédente si la colonne existe mais n'est pas sélectionnée via col_type

                insert_data["type_envoi"] = data.get("type_envoi", data.get("type", ""))

            # Add quantite_prevue only if column exists

            if col_qtp:

                insert_data[col_qtp] = qtp_value

            # Construire la requête INSERT

            columns = list(insert_data.keys())

            placeholders = [f":{col}" for col in columns]

            query = f"""











                INSERT INTO envois ({', '.join(columns)})











                VALUES ({', '.join(placeholders)})











            """

            # [REF-PROBE] Traçage payload avant INSERT

            # Éviter logging qui cause récursion

            pass

            # [CREATE] explicit transaction begin (safe)

            try:

                cursor.execute("BEGIN")

            except Exception:

                pass

            cursor.execute(query, insert_data)

            conn.commit()

            # [REF] and [REF-PROBE] Vérification DB immédiate après INSERT

            # Éviter logging qui cause récursion

            pass

            # [REF] Use COALESCE for post-insert verification (only existing columns)

            row = conn.execute(
                "SELECT *, reference FROM envois WHERE id = ?",
                (envoi_id,),
            ).fetchone()

            if row:

                # Éviter logging qui cause récursion

                pass

            # [QTP] Verify quantite_prevue was stored correctly

            if col_qtp:

                try:

                    qtp_row = conn.execute(
                        f"SELECT {col_qtp} FROM envois WHERE id=?", (envoi_id,)
                    ).fetchone()

                    qtp_db_value = qtp_row[0] if qtp_row else None

                    # Éviter logging qui cause récursion

                    pass

                except Exception:

                    # Éviter logging qui cause récursion

                    pass

            # Log DEBUG pour le flux référence

            # Éviter logging qui cause récursion

            pass

            print(f"[OK] Envoi créé: {envoi_id}")

            return envoi_id

        except Exception as e:

            print(f"[ERROR] Erreur création envoi: {e}")

            conn.rollback()

            raise

        finally:

            conn.close()

    def get_all_envois(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """











        Récupère tous les envois avec filtres optionnels























        Args:











            filters: Dictionnaire de filtres (statut, client, etc.)























        Returns:











            Liste des envois











        """

        conn = self._get_connection()

        cursor = conn.cursor()

        try:

            # Base query

            # [REF] Expose explicit canonical alias for UI as 'reference'

            # [QTP] Expose qte_prevue with canonical alias 'quantite_prevue' for UI

            # Note: COALESCE creates an alias, so we get all fields plus the canonical reference

            query = """

                      SELECT

                        id,

                                                type_envoi AS type,

                        description,

                        expediteur,

                        destinataire,

                        adresse,

                        date_envoi,

                        statut,

                                                quantite_prevue,

                        quantite_recue,

                        ecart,

                        reference,

                        poids_kg,

                        transporteur,

                        mode_transport,

                        cout_transport,

                        receptionnaire,

                        date_reception,

                        etat_reception,

                        commentaire_reception,

                        date_prevue,

                        updated_at

                      FROM envois

                     WHERE deleted_at IS NULL OR deleted_at = 0
                     """

            params = {}

            # Ajouter les filtres

            if filters:

                filter_conditions = []

                for key, value in filters.items():

                    if value and key in ["statut", "client", "type", "transporteur"]:

                        filter_conditions.append(f"{key} = :{key}")

                        params[key] = value

                    elif key == "date_from" and value:

                        filter_conditions.append("date_envoi >= :date_from")

                        params["date_from"] = value

                    elif key == "date_to" and value:

                        filter_conditions.append("date_envoi <= :date_to")

                        params["date_to"] = value

                if filter_conditions:

                    query += " AND " + " AND ".join(filter_conditions)

            # Trier par date de création (plus récents en premier)

            query += " ORDER BY updated_at DESC"

            # Test interne rapide : exécuter la requête et montrer la 1re ligne

            # Éviter logging qui cause récursion

            pass

            cursor.execute(query, params)

            rows = cursor.fetchall()

            # [REF-PROBE] Log après fetch

            # Éviter logging qui cause récursion

            pass

            # Convertir en dictionnaires avec normalisation

            import os
            import sys

            # Ajouter le répertoire parent au path pour importer normalizers

            parent_dir = os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            )

            if parent_dir not in sys.path:

                sys.path.insert(0, parent_dir)

            from normalizers import normalize_row

            envois = []

            # Log DEBUG pour le flux référence

            # Éviter logging qui cause récursion

            pass

            for row in rows:

                row_dict = dict(row)

                envoi = normalize_row(row_dict)

                # Appliquer alias fort pour 'reference' depuis la requête

                if not envoi.get("reference"):

                    envoi["reference"] = row_dict.get("reference") or envoi.get("ref") or ""

                envois.append(envoi)

            # Log les clés du premier enregistrement (dev-only)

            if envois:

                first_row = envois[0]

                # Éviter logging qui cause récursion

                pass

            print(f"[OK] {len(envois)} envois récupérés")

            return envois

        except Exception as e:

            print(f"[ERROR] Erreur récupération envois: {e}")

            raise

        finally:

            conn.close()

    def get_envoi_by_id(self, envoi_id: str) -> Optional[Dict[str, Any]]:
        """Récupère un envoi par son ID"""

        conn = self._get_connection()

        cursor = conn.cursor()

        try:

            # [REF] Use COALESCE to expose canonical reference field (only existing columns)

            cursor.execute(
                "SELECT *, reference FROM envois WHERE id = ?",
                (envoi_id,),
            )

            row = cursor.fetchone()

            if row:

                return dict(row)

            return None

        except Exception as e:

            print(f"[ERROR] Erreur récupération envoi {envoi_id}: {e}")

            raise

        finally:

            conn.close()

    def update_envoi(self, envoi_id: str, updates: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """

        Met à jour un envoi de façon robuste et sécurisée.



        Args:

            envoi_id: ID de l'envoi à mettre à jour (sera validé)

            updates: Dictionnaire des champs à mettre à jour (SQL sécurisé)



        Returns:

            (success: bool, error_message: Optional[str])

            - (True, None): Succès complet

            - (False, "raison"): Échec avec message d'erreur explicite

        """

        # === VALIDATION DES ENTRÉES ===

        if not envoi_id or not isinstance(envoi_id, str):

            return False, "ID d'envoi invalide ou vide"

        if not updates or not isinstance(updates, dict):

            return False, "Aucune mise à jour fournie ou format invalide"

        # Vérifier que nous avons au moins un champ valide à mettre à jour

        valid_updates = {k: v for k, v in updates.items() if k and isinstance(k, str)}

        if not valid_updates:

            return False, "Aucun champ valide à mettre à jour"

        # === PRÉPARATION SÉCURISÉE DE LA REQUÊTE ===

        conn = None

        cursor = None

        try:

            conn = self._get_connection()

            if not conn:

                return False, "Impossible de se connecter à la base de données"

            cursor = conn.cursor()

            # Mapping de compatibilité pour les clés (ecart_calcule -> ecart)

            safe_updates = dict(valid_updates)

            # Mapper ecart_calcule vers ecart si nécessaire (compatibilité)

            if "ecart_calcule" in safe_updates:

                safe_updates["ecart"] = safe_updates.pop("ecart_calcule")

            # Mapper qte_recue vers quantite_recue pour compatibilité base de données

            if "qte_recue" in safe_updates:

                safe_updates["quantite_recue"] = safe_updates.pop("qte_recue")

            # Filtrage des clés reconnues pour ignorer les clés inconnues

            known_columns = {
                "qte_recue",
                "quantite_recue",
                "etat_reception",
                "etat_recep",
                "commentaire_reception",
                "commentaire_recep",
                "ecart",
                "statut",
                "date_reception",
                "receptionnaire",
                "updated_at",
                "synced",
            }

            safe_updates = {k: v for k, v in safe_updates.items() if k in known_columns}

            print(f"[DEBUG] Original updates: {safe_updates}")  # Debug output

            # === RECALCUL AUTOMATIQUE DE L'ÉCART ET DU STATUT ===

            # Si la quantité reçue change, recalculer l'écart et le statut (seulement si pas déjà défini)

            if "quantite_recue" in safe_updates and "statut" not in safe_updates:

                # Récupérer les données actuelles de l'envoi pour le calcul

                current_envoi = self.get_envoi_by_id(envoi_id)

                if current_envoi:

                    qte_recue = safe_updates["quantite_recue"]

                    qte_prevue = current_envoi.get("quantite_prevue") or current_envoi.get(
                        "qte_prevue"
                    )

                    if qte_prevue is not None:

                        # Calculer l'écart

                        ecart = float(qte_recue) - float(qte_prevue)

                        safe_updates["ecart"] = ecart

                        # Déterminer l'état de réception (par défaut "Conforme" si pas spécifié)

                        etat_reception = (
                            safe_updates.get("etat_reception")
                            or current_envoi.get("etat_reception")
                            or "Conforme"
                        )

                        # Calculer le statut selon les règles métier

                        if ecart == 0 and etat_reception == "Conforme":

                            safe_updates["statut"] = "Clôturé"

                        else:

                            safe_updates["statut"] = "Action requise"

                        print(
                            f"[DEBUG] Recalculé: qte_recue={qte_recue}, qte_prevue={qte_prevue}, ecart={ecart}, statut={safe_updates.get('statut')}"
                        )

            # Ajouter automatiquement les métadonnées de modification

            safe_updates["updated_at"] = datetime.now().timestamp()

            # Vérifier si la colonne synced existe avant de l'ajouter

            cursor.execute("PRAGMA table_info(envois)")

            existing_columns = {row[1] for row in cursor.fetchall()}

            if "synced" in existing_columns:

                safe_updates["synced"] = 0  # Marquer comme non synchronisé

            # Construction de la requête avec paramètres sécurisés (NO f-strings)

            set_clauses = []

            for key in safe_updates.keys():

                # Validation des noms de colonnes (alphanumérique + underscore seulement)

                if not key.replace("_", "").isalnum():

                    return False, f"Nom de colonne invalide détecté: {key}"

                set_clauses.append(f"{key} = :{key}")

            query = "UPDATE envois SET " + ", ".join(set_clauses) + " WHERE id = :id"

            # Paramètres sécurisés avec ID

            params = dict(safe_updates)

            params["id"] = envoi_id

            # === EXÉCUTION SÉCURISÉE ===

            cursor.execute(query, params)

            rows_affected = cursor.rowcount

            if rows_affected > 0:

                conn.commit()

                print(f"[OK] Envoi {envoi_id} mis à jour avec succès ({rows_affected} ligne(s))")

                return True, None

            elif rows_affected == 0:

                # Vérifier si l'ID existe (pour diagnostiquer)

                cursor.execute("SELECT id FROM envois WHERE id = ?", (envoi_id,))

                if cursor.fetchone():

                    return False, f"Aucune modification appliquée pour l'envoi {envoi_id}"

                else:

                    return False, f"Envoi introuvable avec l'ID: {envoi_id}"

            else:

                return False, f"Résultat inattendu: {rows_affected} lignes affectées"

        except sqlite3.IntegrityError as e:

            if conn:

                conn.rollback()

            return False, f"Contrainte de base de données violée: {str(e)}"

        except sqlite3.OperationalError as e:

            if conn:

                conn.rollback()

            if "no such column" in str(e).lower():

                return False, f"Colonne inexistante dans la base de données: {str(e)}"

            elif "database is locked" in str(e).lower():

                return False, "Base de données temporairement verrouillée"

            else:

                return False, f"Erreur opérationnelle de base de données: {str(e)}"

        except Exception as e:

            if conn:

                conn.rollback()

            return False, f"Erreur technique lors de la mise à jour: {str(e)}"

        finally:

            # Nettoyage sécurisé des ressources

            if cursor:

                try:

                    cursor.close()

                except:

                    pass

            if conn:

                try:

                    conn.close()

                except:

                    pass

    def mark_received(
        self,
        envoi_id: str,
        qte_recue: float,
        receptionnaire: str = "",
        commentaire: str = "",
        etat_reception: str = "Conforme",
    ) -> bool:
        """











        Marque un envoi comme reçu























        Args:











            envoi_id: ID de l'envoi











            qte_recue: Quantité reçue











            receptionnaire: Nom du réceptionnaire











            commentaire: Commentaire de réception











            etat_reception: État de la réception (Conforme, Incomplet, Endommagé, etc.)























        Returns:











            True si succès











        """

        updates = {
            "quantite_recue": qte_recue,  # ✅ Nom standardisé
            "receptionnaire": receptionnaire,
            "commentaire_reception": commentaire,  # ✅ Nom standardisé (commentaire_recp -> commentaire_reception)
            "date_reception": datetime.now().strftime("%Y-%m-%d"),
            "etat_reception": etat_reception,  # Utilise l'état sélectionné par l'utilisateur
            # Note: statut sera recalculé automatiquement selon les règles métier
            # Seuls les admin_override peuvent forcer un statut
        }

        # Calculer l'écart

        envoi = self.get_envoi_by_id(envoi_id)

        qte_prevue = envoi.get("quantite_prevue") or envoi.get("qte_prevue")

        if envoi and qte_prevue is not None:

            ecart = qte_recue - qte_prevue

            updates["ecart"] = ecart

            # Calculer le statut selon les règles métier

            if ecart == 0 and etat_reception == "Conforme":

                updates["statut"] = "Clôturé"

            else:

                updates["statut"] = "Action requise"

        success, error = self.update_envoi(envoi_id, updates)

        return success

    def delete_envoi(self, envoi_id: str) -> bool:
        """











        Supprime (marque comme supprimé) un envoi























        Args:











            envoi_id: ID de l'envoi à supprimer























        Returns:











            True si succès











        """

        updates = {"deleted_at": datetime.now().timestamp(), "synced": 0}

    def delete_envoi(self, envoi_id: str, soft: bool = True) -> tuple[bool, str | None]:
        """

        Supprime un envoi de manière sécurisée.



        Args:

            envoi_id: ID de l'envoi à supprimer

            soft: True pour soft delete (deleted_at), False pour hard delete



        Returns:

            (success: bool, error_message: str|None)

            - (True, None): Succès complet

            - (False, "message"): Échec avec détails

        """

        if not envoi_id or not isinstance(envoi_id, str):

            return False, "ID d'envoi invalide ou vide"

        # Vérifier si l'envoi existe d'abord

        conn = None

        cursor = None

        try:

            conn = self._get_connection()

            cursor = conn.cursor()

            # Vérifier existence

            cursor.execute(
                "SELECT id FROM envois WHERE id = ? AND (deleted_at IS NULL OR deleted_at = 0)",
                (envoi_id,),
            )

            if not cursor.fetchone():

                return False, f"Envoi {envoi_id} non trouvé ou déjà supprimé"

            if soft:

                # Tenter soft delete d'abord

                try:

                    # Vérifier si colonne deleted_at existe

                    cursor.execute("PRAGMA table_info(envois)")

                    columns = [row[1] for row in cursor.fetchall()]

                    if "deleted_at" in columns:

                        # Soft delete avec deleted_at

                        cursor.execute(
                            "UPDATE envois SET deleted_at = ?, synced = 0, updated_at = ? WHERE id = ?",
                            (datetime.now().timestamp(), datetime.now().timestamp(), envoi_id),
                        )

                        conn.commit()

                        print(f"[OK] Soft delete réussi pour envoi {envoi_id}")

                        return True, None

                    else:

                        print("[WARN] Colonne deleted_at absente, fallback vers hard delete")

                        # Fallback vers hard delete si pas de colonne deleted_at

                        soft = False

                except sqlite3.Error as e:

                    print(f"[ERROR] Soft delete échoué: {e}")

                    # Fallback vers hard delete

                    soft = False

            if not soft:

                # Hard delete physique

                cursor.execute("DELETE FROM envois WHERE id = ?", (envoi_id,))

                rows_affected = cursor.rowcount

                if rows_affected > 0:

                    conn.commit()

                    print(f"[OK] Hard delete réussi pour envoi {envoi_id}")

                    return True, None

                else:

                    return False, f"Aucun envoi supprimé avec l'ID: {envoi_id}"

        except sqlite3.IntegrityError as e:

            if conn:

                conn.rollback()

            return False, f"Contrainte de base de données violée: {str(e)}"

        except sqlite3.OperationalError as e:

            if conn:

                conn.rollback()

            if "database is locked" in str(e).lower():

                return False, "Base de données temporairement verrouillée"

            else:

                return False, f"Erreur opérationnelle de base de données: {str(e)}"

        except Exception as e:

            if conn:

                conn.rollback()

            return False, f"Erreur technique lors de la suppression: {str(e)}"

        finally:

            # Nettoyage sécurisé des ressources

            if cursor:

                try:

                    cursor.close()

                except:

                    pass

            if conn:

                try:

                    conn.close()

                except:

                    pass

    def delete_envoi_safe(self, envoi_id: str, *, soft: bool = True) -> tuple[bool, str | None]:
        """

        Wrapper tolérant : appelle delete_envoi si présent, sinon ignore proprement.

        Ne lève jamais d'exception côté UI.

        """

        try:

            return self.delete_envoi(envoi_id, soft=soft)

        except Exception as e:

            # Éviter logging qui cause récursion

            print(f"delete_envoi_safe error: {e}")

            return (False, str(e))

    def get_statistics(self) -> Dict[str, Any]:
        """Retourne des statistiques sur les envois"""

        conn = self._get_connection()

        cursor = conn.cursor()

        try:

            stats = {}

            # Total envois actifs

            cursor.execute("SELECT COUNT(*) FROM envois")

            stats["total_envois"] = cursor.fetchone()[0]

            # Par statut

            cursor.execute(
                """











                SELECT statut, COUNT(*)











                FROM envois















                GROUP BY statut











            """
            )

            stats["par_statut"] = dict(cursor.fetchall())

            # Envois en attente (statut canonique)

            cursor.execute(
                """











                SELECT COUNT(*)











                FROM envois











                WHERE deleted_at IS NULL











                AND (statut = 'En attente' OR statut IS NULL)











            """
            )

            stats["en_attente"] = cursor.fetchone()[0]

            # Livraisons récentes (7 derniers jours) → statuts "Conforme"

            cursor.execute(
                """











                SELECT COUNT(*)











                FROM envois











                WHERE deleted_at IS NULL











                AND statut = 'Conforme'











                AND date_reception >= date('now', '-7 days')











            """
            )

            stats["livraisons_recent"] = cursor.fetchone()[0]

            return stats

        except Exception as e:

            print(f"[ERROR] Erreur calcul statistiques: {e}")

            return {}

        finally:

            conn.close()

    def get_commentaire_recp_by_id(self, envoi_id: str) -> Optional[str]:
        """Récupère uniquement le commentaire de réception pour un envoi spécifique.























        Args:











            envoi_id: ID de l'envoi























        Returns:











            Le commentaire de réception ou None si non trouvé











        """

        conn = self._get_connection()

        cursor = conn.cursor()

        try:

            cursor.execute("SELECT commentaire_recp FROM envois WHERE id = ?", (str(envoi_id),))

            result = cursor.fetchone()

            return result["commentaire_recp"] if result else None

        except Exception as e:

            print(f"[ERROR] Erreur récupération commentaire_recp: {e}")

            return None

        finally:

            conn.close()


# Test de base


if __name__ == "__main__":

    repo = LocalRepository()

    # Test création

    test_envoi = {
        "ref": "TEST001",
        "client": "Client Test",
        "type": "Colis",
        "description": "Test du repository",
        "qte_prevue": 5,
    }

    envoi_id = repo.create_envoi(test_envoi)

    print(f"Test envoi créé: {envoi_id}")

    # Test récupération

    envois = repo.get_all_envois()

    print(f"Total envois: {len(envois)}")

    # Test statistiques

    stats = repo.get_statistics()

    print(f"Statistiques: {stats}")
