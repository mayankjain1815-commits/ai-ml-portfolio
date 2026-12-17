#!/usr/bin/env python3
"""
Portfolio API (fresh port) for the 3D Atrium site.

Run:
  cd backend && python3 server_8780.py
  # http://127.0.0.1:8780
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
REPO_DETAILS = ROOT / "repo_details.json"
PORT = 8780


def load_details():
    if not REPO_DETAILS.exists():
        return {"featured_slots": [], "all_repos": [], "meta": {"error": "repo_details.json not found"}}
    with open(REPO_DETAILS, "r", encoding="utf-8") as f:
        return json.load(f)


def slug_from_repo_url(url: str) -> str:
    parts = [p for p in (url or "").rstrip("/").split("/") if p]
    return parts[-1] if parts else ""


def find_repo_by_slug(data: dict, slug: str):
    slug_l = (slug or "").lower().strip()
    for item in data.get("featured_slots", []):
        repo_slug = slug_from_repo_url(item.get("url", "")).lower()
        if item.get("slug", "").lower() == slug_l or repo_slug == slug_l or (item.get("title") or "").lower().replace(" ", "-") == slug_l:
            return item
    for item in data.get("all_repos", []):
        repo_slug = slug_from_repo_url(item.get("url", "")).lower()
        if item.get("slug", "").lower() == slug_l or repo_slug == slug_l or (item.get("name") or "").lower().replace(" ", "-") == slug_l:
            return item
    return None


class Handler(BaseHTTPRequestHandler):
    def _json(self, code: int, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        data = load_details()

        if path == "/api/health":
            return self._json(200, {"ok": True, "service": "mayank-portfolio-api", "port": PORT})
        if path == "/api/featured":
            return self._json(200, {"ok": True, "featured_slots": data.get("featured_slots", [])})
        if path == "/api/repos":
            return self._json(200, {"ok": True, "all_repos": data.get("all_repos", []), "note": data.get("meta", {}).get("notes", "")})
        if path == "/api/all":
            return self._json(200, {"ok": True, "featured_slots": data.get("featured_slots", []), "all_repos": data.get("all_repos", []), "meta": data.get("meta", {})})
        if path.startswith("/api/repo/"):
            slug = path.split("/api/repo/", 1)[1].strip()
            repo = find_repo_by_slug(data, slug)
            if not repo:
                return self._json(404, {"ok": False, "error": "not found", "slug": slug})
            return self._json(200, {"ok": True, "repo": repo})
        return self._json(404, {"ok": False, "error": "not found", "path": path})

    def log_message(self, fmt, *args):
        print(f"[portfolio-api:8780] {self.address_string()} - {fmt % args}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Portfolio API listening on http://127.0.0.1:{PORT}")
    print("Endpoints: /api/health, /api/featured, /api/repos, /api/all, /api/repo/<slug>")
    server.serve_forever()
