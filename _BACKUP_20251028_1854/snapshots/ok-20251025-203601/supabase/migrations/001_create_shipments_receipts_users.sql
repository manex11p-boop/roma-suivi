-- 001_create_shipments_receipts_users.sql
-- Create shipments, receipts and users tables for ROMA Logistics

-- Enable pgcrypto for gen_random_uuid() if not present
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS shipments (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  type text,
  description text,
  sender text,
  recipient text,
  address text,
  send_date timestamptz,
  status text,
  qty_expected integer,
  qty_received integer DEFAULT 0,
  gap integer,
  eta timestamptz,
  delivery_state text,
  weight_kg numeric,
  carrier text,
  mode text,
  cost numeric,
  note_receipt text,
  comment_receipt text,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

-- computed gap can be generated server-side if desired; we'll keep app-side

CREATE INDEX IF NOT EXISTS idx_shipments_send_date ON shipments (send_date);
CREATE INDEX IF NOT EXISTS idx_shipments_recipient ON shipments (recipient);
CREATE INDEX IF NOT EXISTS idx_shipments_carrier ON shipments (carrier);
CREATE INDEX IF NOT EXISTS idx_shipments_status ON shipments (status);

CREATE TABLE IF NOT EXISTS receipts (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  shipment_id uuid REFERENCES shipments(id) ON DELETE CASCADE,
  received_qty integer,
  received_at timestamptz DEFAULT now(),
  comment text
);

CREATE TABLE IF NOT EXISTS roma_users (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  username text UNIQUE,
  role text,
  created_at timestamptz DEFAULT now()
);

-- trigger to refresh updated_at
CREATE OR REPLACE FUNCTION trg_set_updated_at()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$;

CREATE TRIGGER trg_shipments_updated_at BEFORE UPDATE ON shipments
FOR EACH ROW EXECUTE PROCEDURE trg_set_updated_at();
