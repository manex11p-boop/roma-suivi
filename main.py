"""Point d'entrée de l'application ROMA Suivi."""

from __future__ import annotations

import sys
from pathlib import Path

from PyQt5.QtWidgets import QApplication

from roma_suivi.config import load_settings
from roma_suivi.datastore.factory import create_datastore
from roma_suivi.datastore.sqlite import SQLiteDataStore
from roma_suivi.logging_setup import configure_logging
from roma_suivi.sync.manager import SyncManager
from roma_suivi.ui.main_window import MainWindow


def main() -> int:  # pragma: no cover - lancement interactif
    settings = load_settings()
    datastore = create_datastore(settings)

    # Toujours disposer d'un stockage local pour la file de mutations
    local_store = SQLiteDataStore(settings.data_dir / "db" / "roma.db")
    local_store.connect()

    remote_store = datastore if not isinstance(datastore, SQLiteDataStore) else None
    sync_manager = SyncManager(local_store, remote_store)
    sync_manager.start()

    logger = configure_logging(Path.cwd(), remote_store)
    logger.info("Application démarrée")

    app = QApplication(sys.argv)
    window = MainWindow(settings, datastore, local_store, sync_manager)
    window.show()
    exit_code = app.exec_()

    sync_manager.stop()
    return exit_code


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
