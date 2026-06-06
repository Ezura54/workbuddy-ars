"""
Persistent SQLite Citation Verification Cache (Codex v3.11.0 style)

Stores citation verification results across WorkBuddy sessions.
Eliminates redundant API calls for previously-verified references.

Schema:
  citations(title_hash, title, authors, year, status, api_sources, 
            verified_at, expires_at, contamination_signal)

Usage:
  python citation_cache.py verify "Paper Title" "Author Name"
  python citation_cache.py invalidate "Paper Title"
  python citation_cache.py list
  python citation_cache.py stats
  python citation_cache.py invalidate --all
"""

import sqlite3
import hashlib
import json
import os
import sys
import time
import argparse
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any, Tuple

# ═══════════════════════════
# Configuration
# ═══════════════════════════

CACHE_DIR = os.path.expanduser("~/.workbuddy/data")
CACHE_DB = os.path.join(CACHE_DIR, "citation_cache.db")
DEFAULT_TTL_DAYS = 30
TZ = timezone(timedelta(hours=8))

# Verification status hierarchy
STATUS_PRIORITY = {
    "VERIFIED": 4,
    "PARTIAL": 3,
    "UNMATCHED": 2,
    "NOT_FOUND": 1,
    "EXPIRED": 0
}

# ═══════════════════════════
# Database Layer
# ═══════════════════════════

def _get_db() -> sqlite3.Connection:
    """Get or create the cache database."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    conn = sqlite3.connect(CACHE_DB)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS citations (
            title_hash TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            authors TEXT,
            year INTEGER,
            doi TEXT,
            status TEXT NOT NULL DEFAULT 'UNKNOWN',
            api_sources TEXT,           -- JSON: {"openalex": true, "crossref": true, "s2": false}
            verified_at TEXT,
            expires_at TEXT,
            contamination_signal TEXT,
            verification_count INTEGER DEFAULT 1,
            last_api_latency_ms INTEGER,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_status ON citations(status)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_expires ON citations(expires_at)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_title ON citations(title)
    """)
    conn.commit()
    return conn


def _hash_title(title: str) -> str:
    """Generate deterministic hash for title lookup."""
    normalized = title.lower().strip()
    # Remove punctuation for fuzzy matching
    import re
    normalized = re.sub(r'[^\w\s]', '', normalized)
    normalized = re.sub(r'\s+', ' ', normalized)
    return hashlib.sha256(normalized.encode()).hexdigest()[:32]


# ═══════════════════════════
# Cache Operations
# ═══════════════════════════

def lookup(title: str) -> Optional[Dict]:
    """Look up a citation in the cache. Returns None if not found or expired."""
    conn = _get_db()
    h = _hash_title(title)
    
    row = conn.execute(
        "SELECT * FROM citations WHERE title_hash = ?", (h,)
    ).fetchone()
    
    if not row:
        conn.close()
        return None
    
    result = dict(row)
    
    # Check expiration
    if result.get("expires_at"):
        try:
            expires = datetime.fromisoformat(result["expires_at"])
            if datetime.now(TZ) > expires:
                # Mark as expired
                conn.execute(
                    "UPDATE citations SET status = 'EXPIRED' WHERE title_hash = ?", (h,)
                )
                conn.commit()
                result["status"] = "EXPIRED"
        except (ValueError, TypeError):
            pass
    
    # Parse JSON fields
    if result.get("api_sources"):
        try:
            result["api_sources"] = json.loads(result["api_sources"])
        except json.JSONDecodeError:
            result["api_sources"] = {}
    
    conn.close()
    return result


def store(title: str, status: str, api_sources: Dict = None, 
          authors: str = None, year: int = None, doi: str = None,
          contamination_signal: str = None,
          ttl_days: int = DEFAULT_TTL_DAYS) -> Dict:
    """Store or update a citation verification result."""
    conn = _get_db()
    h = _hash_title(title)
    
    now = datetime.now(TZ)
    expires = now + timedelta(days=ttl_days)
    
    # Merge with existing if present
    existing = conn.execute("SELECT * FROM citations WHERE title_hash = ?", (h,)).fetchone()
    
    if existing:
        existing = dict(existing)
        existing_sources = json.loads(existing.get("api_sources", "{}"))
        
        # Merge API sources (use best result)
        if api_sources:
            existing_sources.update(api_sources)
        
        # Use best status between old and new
        final_status = status
        if existing["status"] != "EXPIRED":
            old_priority = STATUS_PRIORITY.get(existing["status"], 0)
            new_priority = STATUS_PRIORITY.get(status, 0)
            if old_priority > new_priority:
                final_status = existing["status"]
        
        conn.execute("""
            UPDATE citations SET 
                status = ?, api_sources = ?, verified_at = ?, expires_at = ?,
                contamination_signal = COALESCE(?, contamination_signal),
                verification_count = verification_count + 1,
                authors = COALESCE(?, authors),
                year = COALESCE(?, year),
                doi = COALESCE(?, doi)
            WHERE title_hash = ?
        """, (
            final_status,
            json.dumps(existing_sources),
            now.isoformat(),
            expires.isoformat(),
            contamination_signal,
            authors, year, doi,
            h
        ))
    else:
        conn.execute("""
            INSERT INTO citations 
            (title_hash, title, authors, year, doi, status, api_sources, 
             verified_at, expires_at, contamination_signal)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            h, title, authors, year, doi, status,
            json.dumps(api_sources or {}),
            now.isoformat(),
            expires.isoformat(),
            contamination_signal
        ))
    
    conn.commit()
    
    result = {
        "title_hash": h,
        "title": title,
        "status": status,
        "api_sources": api_sources or {},
        "verified_at": now.isoformat(),
        "expires_at": expires.isoformat(),
        "cached": True,
        "is_update": bool(existing)
    }
    
    conn.close()
    return result


def invalidate(title: Optional[str] = None, all_entries: bool = False) -> int:
    """Invalidate cached entries. Returns count of invalidated entries."""
    conn = _get_db()
    
    if all_entries:
        count = conn.execute("SELECT COUNT(*) FROM citations").fetchone()[0]
        conn.execute("DELETE FROM citations")
        conn.commit()
        conn.close()
        return count
    
    if title:
        h = _hash_title(title)
        count = conn.execute(
            "SELECT COUNT(*) FROM citations WHERE title_hash = ?", (h,)
        ).fetchone()[0]
        conn.execute("DELETE FROM citations WHERE title_hash = ?", (h,))
        conn.commit()
        conn.close()
        return count
    
    conn.close()
    return 0


def list_entries(limit: int = 50, status_filter: str = None) -> List[Dict]:
    """List cached entries."""
    conn = _get_db()
    
    query = "SELECT * FROM citations"
    params = []
    if status_filter:
        query += " WHERE status = ?"
        params.append(status_filter)
    query += " ORDER BY verified_at DESC LIMIT ?"
    params.append(limit)
    
    rows = conn.execute(query, params).fetchall()
    results = []
    for row in rows:
        r = dict(row)
        if r.get("api_sources"):
            try:
                r["api_sources"] = json.loads(r["api_sources"])
            except json.JSONDecodeError:
                r["api_sources"] = {}
        results.append(r)
    
    conn.close()
    return results


def stats() -> Dict:
    """Get cache statistics."""
    conn = _get_db()
    
    total = conn.execute("SELECT COUNT(*) FROM citations").fetchone()[0]
    verified = conn.execute(
        "SELECT COUNT(*) FROM citations WHERE status = 'VERIFIED'"
    ).fetchone()[0]
    partial = conn.execute(
        "SELECT COUNT(*) FROM citations WHERE status = 'PARTIAL'"
    ).fetchone()[0]
    expired = conn.execute(
        "SELECT COUNT(*) FROM citations WHERE status = 'EXPIRED'"
    ).fetchone()[0]
    
    # Hit rate: entries verified more than once
    hits = conn.execute(
        "SELECT COUNT(*) FROM citations WHERE verification_count > 1"
    ).fetchone()[0]
    
    # Estimated API calls saved
    total_verifications = conn.execute(
        "SELECT SUM(verification_count) FROM citations"
    ).fetchone()[0] or 0
    
    conn.close()
    
    return {
        "total": total,
        "verified": verified,
        "partial": partial,
        "expired": expired,
        "cache_hits": hits,
        "total_verifications": total_verifications,
        "api_calls_saved": total_verifications - total,
        "hit_rate": hits / total if total > 0 else 0,
        "db_path": CACHE_DB
    }


def is_fresh(title: str, min_status: str = "PARTIAL") -> Tuple[bool, Optional[Dict]]:
    """Check if a citation has a fresh, acceptable cached result."""
    result = lookup(title)
    if not result:
        return False, None
    
    if result.get("status") == "EXPIRED":
        return False, result
    
    required_priority = STATUS_PRIORITY.get(min_status, 0)
    actual_priority = STATUS_PRIORITY.get(result.get("status", ""), 0)
    
    if actual_priority >= required_priority:
        return True, result
    
    return False, result


# ═══════════════════════════
# CLI
# ═══════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Persistent SQLite Citation Verification Cache"
    )
    sub = parser.add_subparsers(dest="command")
    
    # verify — check cache first, return result
    verify = sub.add_parser("verify", help="Verify citation (cache-first)")
    verify.add_argument("title", help="Citation title")
    verify.add_argument("authors", nargs="?", help="Authors")
    verify.add_argument("--json", action="store_true", help="JSON output")
    
    # store — manually store a verification result
    store_cmd = sub.add_parser("store", help="Manually store verification result")
    store_cmd.add_argument("title", help="Citation title")
    store_cmd.add_argument("--status", required=True, 
                          choices=["VERIFIED", "PARTIAL", "UNMATCHED", "NOT_FOUND"])
    store_cmd.add_argument("--authors")
    store_cmd.add_argument("--year", type=int)
    store_cmd.add_argument("--doi")
    store_cmd.add_argument("--sources", help="JSON: {\"openalex\": true, ...}")
    store_cmd.add_argument("--contamination")
    store_cmd.add_argument("--ttl", type=int, default=DEFAULT_TTL_DAYS,
                          help=f"Days until expiry (default: {DEFAULT_TTL_DAYS})")
    
    # invalidate
    invalidate_cmd = sub.add_parser("invalidate", help="Invalidate cached entries")
    invalidate_cmd.add_argument("title", nargs="?", help="Citation title to invalidate")
    invalidate_cmd.add_argument("--all", action="store_true", 
                               help="Invalidate entire cache")
    
    # list
    list_cmd = sub.add_parser("list", help="List cached entries")
    list_cmd.add_argument("--limit", type=int, default=50)
    list_cmd.add_argument("--status", help="Filter by status")
    list_cmd.add_argument("--json", action="store_true")
    
    # stats
    stats_cmd = sub.add_parser("stats", help="Cache statistics")
    stats_cmd.add_argument("--json", action="store_true")
    
    args = parser.parse_args()
    
    if args.command == "verify":
        result = lookup(args.title)
        if args.json:
            print(json.dumps({"cached": result is not None, "data": result}, 
                           ensure_ascii=False, indent=2))
        else:
            if result:
                print(f"[CACHE HIT] {args.title}")
                print(f"  Status: {result.get('status')}")
                print(f"  Verified: {result.get('verified_at')}")
                print(f"  Expires: {result.get('expires_at')}")
                print(f"  Count: {result.get('verification_count')}")
            else:
                print(f"[CACHE MISS] {args.title}")
    
    elif args.command == "store":
        sources = json.loads(args.sources) if args.sources else {}
        result = store(
            args.title, args.status, sources,
            args.authors, args.year, args.doi,
            args.contamination, args.ttl
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.command == "invalidate":
        count = invalidate(args.title, args.all)
        print(f"Invalidated {count} entries")
    
    elif args.command == "list":
        entries = list_entries(args.limit, args.status)
        if args.json:
            print(json.dumps(entries, ensure_ascii=False, indent=2))
        else:
            for e in entries:
                icon = {"VERIFIED": "V", "PARTIAL": "P", "UNMATCHED": "U", 
                       "NOT_FOUND": "X", "EXPIRED": "E"}.get(e.get("status", ""), "?")
                print(f"[{icon}] {e.get('title','')[:60]}")
                print(f"     {e.get('verified_at','')}  count={e.get('verification_count',0)}")
    
    elif args.command == "stats":
        s = stats()
        if args.json:
            print(json.dumps(s, ensure_ascii=False, indent=2))
        else:
            print(f"Citation Cache Statistics")
            print(f"  Total entries:     {s['total']}")
            print(f"  Verified:          {s['verified']}")
            print(f"  Partial:           {s['partial']}")
            print(f"  Expired:           {s['expired']}")
            print(f"  Cache hits:        {s['cache_hits']}")
            print(f"  API calls saved:   {s['api_calls_saved']}")
            print(f"  Hit rate:          {s['hit_rate']:.0%}")
            print(f"  DB:                {s['db_path']}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
