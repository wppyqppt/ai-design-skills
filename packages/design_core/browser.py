"""
Persistent Playwright Chromium Browser Pool for `design_core`.

Eliminates repeated ~1.5–2.5s browser cold starts across MCP tool calls,
Web Studio HTTP requests, multi-size batch renders, and PPTX exports by
maintaining a thread-safe, lazily-started Chromium instance inside a dedicated
worker thread (so it works seamlessly even when invoked from an asyncio event
loop such as FastMCP or Starlette!).
"""

from __future__ import annotations

import atexit
import concurrent.futures
import threading
import time
from typing import Any, Callable, Optional, TypeVar

T = TypeVar("T")


class BrowserPool:
    """Thread-safe persistent Chromium session hosted on a single Playwright owner thread."""

    def __init__(self, idle_timeout_sec: float = 300.0) -> None:
        self._idle_timeout_sec = idle_timeout_sec
        self._executor: Optional[concurrent.futures.ThreadPoolExecutor] = None
        self._lock = threading.Lock()
        self._pw = None
        self._browser = None
        self._last_used = 0.0
        self._uses = 0
        self._launches = 0

    def _ensure_executor(self) -> concurrent.futures.ThreadPoolExecutor:
        with self._lock:
            if self._executor is None:
                self._executor = concurrent.futures.ThreadPoolExecutor(
                    max_workers=1, thread_name_prefix="ads-playwright"
                )
            return self._executor

    def _ensure_browser_on_worker(self):
        from playwright.sync_api import sync_playwright

        now = time.monotonic()
        if self._browser is not None:
            try:
                if self._browser.is_connected():
                    self._last_used = now
                    return self._browser
            except Exception:
                pass
            self._close_on_worker()

        self._pw = sync_playwright().start()
        try:
            self._browser = self._pw.chromium.launch(headless=True)
        except Exception:
            self._browser = self._pw.chromium.launch(channel="chromium", headless=True)
        self._launches += 1
        self._last_used = now
        return self._browser

    def _close_on_worker(self) -> None:
        if self._browser is not None:
            try:
                self._browser.close()
            except Exception:
                pass
            self._browser = None
        if self._pw is not None:
            try:
                self._pw.stop()
            except Exception:
                pass
            self._pw = None

    def run(self, fn: Callable[[Any], T]) -> T:
        """Execute `fn(browser)` on the Playwright owner thread, reusing the warm Chromium instance."""
        ex = self._ensure_executor()

        def _wrapped() -> T:
            browser = self._ensure_browser_on_worker()
            self._uses += 1
            try:
                return fn(browser)
            finally:
                self._last_used = time.monotonic()

        return ex.submit(_wrapped).result()

    def stats(self) -> dict:
        return {
            "active": self._browser is not None,
            "launches": self._launches,
            "reused_calls": max(0, self._uses - self._launches),
            "total_calls": self._uses,
        }

    def close(self) -> None:
        with self._lock:
            ex = self._executor
            self._executor = None
        if ex is not None:
            try:
                ex.submit(self._close_on_worker).result(timeout=10)
            except Exception:
                pass
            ex.shutdown(wait=False)


_GLOBAL_POOL = BrowserPool()
atexit.register(_GLOBAL_POOL.close)


def get_browser_pool() -> BrowserPool:
    return _GLOBAL_POOL
