from __future__ import annotations

"""Interface de stockage pour ROMA Suivi."""


from abc import ABC, abstractmethod
from typing import Dict, Iterable, List, Optional

from ..models.shipment import Shipment
from ..models.user import User


class DataStoreBase(ABC):
    """Contrat des opÃ©rations de persistance."""

    @abstractmethod
    def connect(self) -> None:
        """Initialise la connexion et crÃ©e le schÃ©ma au besoin."""

    @abstractmethod
    def list_shipments(
        self, filters: Optional[Dict[str, str]] = None
    ) -> List[Shipment]:
        """Retourne les envois disponibles."""

    @abstractmethod
    def get_shipment(self, shipment_id: str) -> Optional[Shipment]:
        """RÃ©cupÃ¨re un envoi spÃ©cifique."""

    @abstractmethod
    def upsert_shipment(self, shipment: Shipment) -> Shipment:
        """CrÃ©e ou met Ã  jour un envoi."""

    @abstractmethod
    def delete_shipment(self, shipment_id: str) -> None:
        """Supprime un envoi."""

    @abstractmethod
    def list_users(self) -> List[User]:
        """Retourne la liste des utilisateurs."""

    @abstractmethod
    def log_audit(
        self, objet: str, objet_id: str, action: str, par_user: str, details: Dict
    ) -> None:
        """Enregistre une trace d'audit."""

    @abstractmethod
    def sync_changes(self, payloads: Iterable[Dict]) -> None:
        """Applique une liste de mutations reÃ§ues du serveur."""

    # MÃ©thodes spÃ©cifiques au stockage local (file de mutations)
    def queue_mutation(self, mutation: Dict) -> None:  # pragma: no cover - optionnel
        raise NotImplementedError

    def fetch_mutations(self) -> List[Dict]:  # pragma: no cover - optionnel
        raise NotImplementedError
