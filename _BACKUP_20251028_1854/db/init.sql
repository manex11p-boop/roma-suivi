CREATE TABLE IF NOT EXISTS envois (
  id TEXT PRIMARY KEY,
  type TEXT, description TEXT, expediteur TEXT, destinataire TEXT, adresse TEXT,
  date_envoi TEXT, date_prevue TEXT, statut TEXT,
  quantite_prevue REAL, quantite_recue REAL, ecart REAL,
  delai_calcule INTEGER, receptionnaire TEXT, date_reception TEXT,
  commentaire_reception TEXT, etat_reception TEXT,
  poids_kg REAL, transporteur TEXT, mode TEXT, cout_transport REAL,
  created_at TEXT, updated_at TEXT
);
CREATE TABLE IF NOT EXISTS utilisateurs (
  id TEXT PRIMARY KEY,
  nom TEXT, email TEXT UNIQUE, role TEXT, actif INTEGER,
  created_at TEXT, updated_at TEXT
);
CREATE TABLE IF NOT EXISTS audit_log (
  id TEXT PRIMARY KEY,
  objet TEXT, objet_id TEXT, action TEXT, par_user TEXT,
  details TEXT, created_at TEXT
);
