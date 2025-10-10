"""Minimal Supabase wrapper for ROMA Logistics.

Requires python-dotenv to load .env and supabase client from supabase.
This module exposes a SupabaseClient class with basic CRUD used by the app.
"""

import os
import logging
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
ENV = os.getenv("ENV", "dev")

try:
    from supabase import create_client

    HAS_SUPABASE = True
except Exception:
    HAS_SUPABASE = False

logger = logging.getLogger(__name__)


class SupabaseClient:
    def __init__(self):
        if not HAS_SUPABASE:
            raise RuntimeError("supabase package not available")
        if not SUPABASE_URL or not SUPABASE_ANON_KEY:
            raise RuntimeError("SUPABASE_URL or SUPABASE_ANON_KEY missing")
        # Try to create the official client. Some versions may raise TypeError due
        # to incompatible httpx/client signatures (proxy kwarg). If that happens
        # fall back to a minimal REST implementation using requests.
        try:
            self.client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
            self._use_requests = False
        except TypeError:
            # fall back
            import requests

            self.requests = requests
            self._use_requests = True
            self._rest_base = SUPABASE_URL.rstrip("/") + "/rest/v1"
            self._headers = {
                "apikey": SUPABASE_ANON_KEY,
                "Authorization": f"Bearer {SUPABASE_ANON_KEY}",
                "Content-Type": "application/json",
            }
        except Exception:
            # propagate other errors
            raise

    def _repr_resp(self, resp):
        """Safely return a representation of a response object for logging.
        It prefers JSON/data if available, falls back to text or str()."""
        try:
            if hasattr(resp, "json"):
                try:
                    return resp.json()
                except Exception:
                    pass
            if hasattr(resp, "data"):
                return getattr(resp, "data")
            if hasattr(resp, "text"):
                return getattr(resp, "text")
            return str(resp)
        except Exception:
            return repr(resp)

    def list_shipments(
        self, limit=100, offset=0, filters: Optional[Dict[str, Any]] = None
    ):
        if not getattr(self, "_use_requests", False):
            q = (
                self.client.table("shipments")
                .select("*")
                .order("send_date", desc=True)
                .limit(limit)
                .offset(offset)
            )
            # apply simple filters: status, carrier, date range
            if filters:
                if "status" in filters:
                    q = q.eq("status", filters["status"])
                if "carrier" in filters:
                    q = q.eq("carrier", filters["carrier"])
                if "send_date_gte" in filters:
                    q = q.gte("send_date", filters["send_date_gte"])
                if "send_date_lte" in filters:
                    q = q.lte("send_date", filters["send_date_lte"])
            res = q.execute()
            if res.status_code >= 400:
                logger.error("Supabase list_shipments failed: %s", self._repr_resp(res))
                raise RuntimeError("Supabase error")
            return res.data

        # requests-based REST fallback
        params = {
            "select": "*",
            "order": "send_date.desc",
            "limit": limit,
            "offset": offset,
        }
        try:
            r = self.requests.get(
                self._rest_base + "/shipments", params=params, headers=self._headers
            )
            if r.status_code >= 400:
                logger.error("Supabase REST list failed: %s", self._repr_resp(r))
                raise RuntimeError("Supabase REST error")
            return r.json()
        except Exception:
            raise

    def health_check(self) -> bool:
        """Simple connectivity check: try to select 1 row from shipments."""
        try:
            if getattr(self, "_use_requests", False):
                # try shipments then envois
                try:
                    self.rest_select("shipments", select="id", limit=1)
                    return True
                except Exception:
                    try:
                        self.rest_select("envois", select="id", limit=1)
                        return True
                    except Exception:
                        return False
            else:
                res = self.client.table("shipments").select("id").limit(1).execute()
                return getattr(res, "status_code", 200) < 400
        except Exception:
            return False

    # Generic helpers so callers can operate on arbitrary table names
    def rest_select(
        self,
        table: str,
        select: str = "*",
        limit: int = 100,
        offset: int = 0,
        params: Optional[Dict[str, Any]] = None,
    ):
        if not getattr(self, "_use_requests", False):
            q = self.client.table(table).select(select).limit(limit).offset(offset)
            if params:
                # apply simple eq filters if provided
                for k, v in params.items():
                    q = q.eq(k, v)
            res = q.execute()
            if getattr(res, "status_code", 200) >= 400:
                raise RuntimeError("Supabase error")
            return res.data

        # REST
        p = {"select": select, "limit": limit, "offset": offset}
        if params:
            p.update(params)
        r = self.requests.get(
            self._rest_base + f"/{table}", params=p, headers=self._headers
        )
        if r.status_code >= 400:
            logger.error("Supabase REST select failed: %s", self._repr_resp(r))
            raise RuntimeError(
                f"Supabase REST error: {r.status_code} {self._repr_resp(r)}"
            )
        try:
            return r.json()
        except Exception:
            return r.text or None

    def rest_insert(
        self, table: str, payload: Dict[str, Any], return_representation: bool = True
    ):
        if not getattr(self, "_use_requests", False):
            res = self.client.table(table).insert(payload).execute()
            if getattr(res, "status_code", 200) >= 400:
                raise RuntimeError("Supabase error")
            return res.data

        headers = dict(self._headers)
        if return_representation:
            headers["Prefer"] = "return=representation"
        r = self.requests.post(
            self._rest_base + f"/{table}", json=payload, headers=headers
        )
        if r.status_code >= 400:
            logger.error("Supabase REST insert failed: %s", self._repr_resp(r))
            raise RuntimeError(
                f"Supabase REST error: {r.status_code} {self._repr_resp(r)}"
            )
        try:
            return r.json()
        except Exception:
            return r.text or None

    def rest_update(
        self,
        table: str,
        filter_expr: str,
        updates: Dict[str, Any],
        return_representation: bool = True,
    ):
        if not getattr(self, "_use_requests", False):
            res = self.client.table(table).update(updates).filter(filter_expr).execute()
            if getattr(res, "status_code", 200) >= 400:
                raise RuntimeError("Supabase error")
            return res.data

        headers = dict(self._headers)
        if return_representation:
            headers["Prefer"] = "return=representation"
        # filter_expr is expected like "id=eq.<uuid>"
        r = self.requests.patch(
            self._rest_base + f"/{table}?{filter_expr}", json=updates, headers=headers
        )
        if r.status_code >= 400:
            logger.error("Supabase REST update failed: %s", self._repr_resp(r))
            raise RuntimeError(
                f"Supabase REST error: {r.status_code} {self._repr_resp(r)}"
            )
        try:
            return r.json()
        except Exception:
            return r.text or None

    def rest_delete(self, table: str, filter_expr: str):
        if not getattr(self, "_use_requests", False):
            res = self.client.table(table).delete().filter(filter_expr).execute()
            if getattr(res, "status_code", 200) >= 400:
                raise RuntimeError("Supabase error")
            return res.data

        r = self.requests.delete(
            self._rest_base + f"/{table}?{filter_expr}", headers=self._headers
        )
        if r.status_code >= 400:
            logger.error("Supabase REST delete failed: %s", self._repr_resp(r))
            raise RuntimeError(
                f"Supabase REST error: {r.status_code} {self._repr_resp(r)}"
            )
        try:
            return r.json()
        except Exception:
            return r.text or None

    def create_shipment(self, payload: Dict[str, Any]):
        if not getattr(self, "_use_requests", False):
            res = self.client.table("shipments").insert(payload).execute()
            if res.status_code >= 400:
                logger.error(
                    "Supabase create_shipment failed: %s", self._repr_resp(res)
                )
                raise RuntimeError("Supabase error")
            return res.data[0]

        # requests REST fallback
        try:
            headers = dict(self._headers)
            headers["Prefer"] = "return=representation"
            r = self.requests.post(
                self._rest_base + "/shipments", json=payload, headers=headers
            )
            if r.status_code >= 400:
                logger.error("Supabase REST create failed: %s", self._repr_resp(r))
                raise RuntimeError("Supabase REST error")
            try:
                data = r.json()
                return data[0] if isinstance(data, list) and data else data
            except Exception:
                return r.text or None
        except Exception:
            raise

    def update_shipment(self, shipment_id: str, updates: Dict[str, Any]):
        if not getattr(self, "_use_requests", False):
            res = (
                self.client.table("shipments")
                .update(updates)
                .eq("id", shipment_id)
                .execute()
            )
            if res.status_code >= 400:
                logger.error(
                    "Supabase update_shipment failed: %s", self._repr_resp(res)
                )
                raise RuntimeError("Supabase error")
            return res.data

        try:
            headers = dict(self._headers)
            headers["Prefer"] = "return=representation"
            # use query param to match id
            r = self.requests.patch(
                self._rest_base + f"/shipments?id=eq.{shipment_id}",
                json=updates,
                headers=headers,
            )
            if r.status_code >= 400:
                logger.error("Supabase REST update failed: %s", self._repr_resp(r))
                raise RuntimeError("Supabase REST error")
            try:
                return r.json()
            except Exception:
                return r.text or None
        except Exception:
            raise

    def delete_shipment(self, shipment_id: str):
        if not getattr(self, "_use_requests", False):
            res = (
                self.client.table("shipments").delete().eq("id", shipment_id).execute()
            )
            if res.status_code >= 400:
                logger.error(
                    "Supabase delete_shipment failed: %s", self._repr_resp(res)
                )
                raise RuntimeError("Supabase error")
            return True

        try:
            r = self.requests.delete(
                self._rest_base + f"/shipments?id=eq.{shipment_id}",
                headers=self._headers,
            )
            if r.status_code >= 400:
                logger.error("Supabase REST delete failed: %s", self._repr_resp(r))
                raise RuntimeError("Supabase REST error")
            return True
        except Exception:
            raise

    def create_receipt(self, payload: Dict[str, Any]):
        if not getattr(self, "_use_requests", False):
            res = self.client.table("receipts").insert(payload).execute()
            if res.status_code >= 400:
                logger.error("Supabase create_receipt failed: %s", self._repr_resp(res))
                raise RuntimeError("Supabase error")
            return res.data[0]

        try:
            headers = dict(self._headers)
            headers["Prefer"] = "return=representation"
            r = self.requests.post(
                self._rest_base + "/receipts", json=payload, headers=headers
            )
            if r.status_code >= 400:
                logger.error(
                    "Supabase REST create_receipt failed: %s", self._repr_resp(r)
                )
                raise RuntimeError("Supabase REST error")
            try:
                data = r.json()
                return data[0] if isinstance(data, list) and data else data
            except Exception:
                return r.text or None
        except Exception:
            raise
