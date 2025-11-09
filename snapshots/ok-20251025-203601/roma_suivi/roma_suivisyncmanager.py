




from __future__ import annotations


"""Gestion de la synchronisation hors-ligne/ligne."""








import threading
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Iterable

from ..datastore.base import DataStoreBase
from ..datastore.sqlite import SQLiteDataStore
from ..models.shipment import Shipment


@dataclass


class Mutation:


    """Reprà©sente une mutation de donnà©es locale."""





    action: str





    data: dict





    timestamp: datetime








class SyncManager:


    """Assure la synchronisation avec la source de và©rità©."""





    def __init__(


        self,


        local_store: SQLiteDataStore,


        remote_store: DataStoreBase | None,


        notifier: Callable[[str], None] | None = None,


        interval_s: int = 10,


    ) -> None:





        self.local_store = local_store





        self.remote_store = remote_store





        self.notifier = notifier or (lambda message: None)





        self.interval_s = max(5, interval_s)





        self._stop = threading.Event()





        self._thread: threading.Thread | None = None





    def start(self) -> None:


        """Lance le thread de synchronisation."""





        if self.remote_store is None:





            return





        if self._thread and self._thread.is_alive():





            return





        self._thread = threading.Thread(target=self._run, daemon=True)





        self._thread.start()





    def stop(self) -> None:


        """Arrête le thread."""





        self._stop.set()





        if self._thread:





            self._thread.join(timeout=2)





    def _run(self) -> None:





        while not self._stop.is_set():





            try:





                self.flush_mutations()





            except Exception as exc:  # pragma: no cover - log en production





                self.notifier(f"Erreur de synchronisation: {exc}")





            finally:





                time.sleep(self.interval_s)





    def queue_mutation(self, mutation: Mutation) -> None:


        """Empile une mutation dans la base locale."""





        self.local_store.queue_mutation(


            {


                "action": mutation.action,


                "data": mutation.data,


                "timestamp": mutation.timestamp.isoformat(),


            }


        )





    def flush_mutations(self) -> None:


        """Tente d'envoyer les mutations vers le serveur."""





        if self.remote_store is None:





            return





        payloads = self.local_store.fetch_mutations()





        if not payloads:





            return





        for payload in payloads:





            if payload.get("action") == "delete":





                self.remote_store.delete_shipment(payload["data"]["id"])





            else:





                shipment = Shipment.from_dict(payload["data"])





                self.remote_store.upsert_shipment(shipment)





        self.notifier(f"Synchronisation de {len(payloads)} mutation(s) effectuà©e")





    def apply_remote_changes(self, changes: Iterable[dict]) -> None:


        """Applique des changements reà§us du cloud."""





        self.local_store.sync_changes(changes)


