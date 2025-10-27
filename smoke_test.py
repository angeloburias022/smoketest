#!/usr/bin/env python3
"""
Simplified smoke test for API endpoints using OpenAPI docs.

Features:
- Logs each endpoint response
- Supports service name prefix (--service-name)
- Supports custom headers (--header)
- Validates endpoints are reachable
- Step-by-step logging

Usage:
    python smoke_test.py http://localhost:8080 --service-name=iam
    python smoke_test.py http://localhost:8080 --header "X-TENANT-ID=312312312"
    python smoke_test.py http://localhost:8080 --header "Authorization=Bearer token123" --header "X-API-Key=abc"
"""

import argparse
import logging
import sys
from typing import Dict

import requests
import urllib3

# Suppress SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Constants
OPENAPI_DOCS_PATH = "/v3/api-docs"
REQUEST_TIMEOUT = 10

# -----------------------------
# Data Models
# -----------------------------
class EndpointResult:
    def __init__(self, method: str, path: str, status_code: int, detail: str):
        self.method = method
        self.path = path
        self.status_code = status_code
        self.detail = detail

# -----------------------------
# Core Classes
# -----------------------------
class SmokeTest:
    def __init__(self, base_url: str, service_name: str = "", headers: Dict[str, str] = None):
        self.base_url = base_url.rstrip("/")
        self.service_name = service_name.strip().strip("/")
        self.custom_headers = headers or {}
        self.session = requests.Session()
        self.session.headers.update(self.custom_headers)
        self.logger = self._setup_logger()
        self.results = []

    def _setup_logger(self) -> logging.Logger:
        logger = logging.getLogger("smoke_test")
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler(sys.stdout)
            formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        return logger

    def run(self) -> int:
        self.logger.info(f"Starting smoke test for API: {self.base_url}")
        if self.custom_headers:
            self.logger.info(f"Custom headers: {self.custom_headers}")
        
        # Step 1: Fetch OpenAPI docs
        paths = self._fetch_openapi_paths()
        if not paths:
            self.logger.error("No endpoints discovered, aborting.")
            return 1

        self.logger.info(f"Discovered {len(paths)} endpoint(s)")

        # Step 2: Test endpoints
        for path, methods in paths.items():
            for method in methods.keys():
                # Prepend service name to path if provided
                if self.service_name:
                    full_path = f"/{self.service_name}{path}"
                else:
                    full_path = path
                self._test_endpoint(method.upper(), full_path)

        # Step 3: Print summary
        return self._print_summary()

    def _fetch_openapi_paths(self) -> Dict[str, Dict]:
        """Fetch OpenAPI docs and return paths dictionary."""
        docs_path = OPENAPI_DOCS_PATH
        if self.service_name:
            docs_path = f"/{self.service_name}{docs_path}"
        
        url = f"{self.base_url}{docs_path}"
        try:
            resp = self.session.get(url, timeout=REQUEST_TIMEOUT, verify=False)
            resp.raise_for_status()
            data = resp.json()
            return data.get("paths", {})
        except Exception as e:
            self.logger.error(f"Failed to fetch OpenAPI docs from {url}: {e}")
            return {}

    def _test_endpoint(self, method: str, path: str):
        """Test a single endpoint and log the response."""
        url = f"{self.base_url}{path}"
        try:
            if method == "GET":
                resp = self.session.get(url, timeout=REQUEST_TIMEOUT, verify=False)
            elif method == "POST":
                resp = self.session.post(url, json={}, timeout=REQUEST_TIMEOUT, verify=False)
            elif method == "PUT":
                resp = self.session.put(url, json={}, timeout=REQUEST_TIMEOUT, verify=False)
            elif method == "PATCH":
                resp = self.session.patch(url, json={}, timeout=REQUEST_TIMEOUT, verify=False)
            elif method == "DELETE":
                resp = self.session.delete(url, timeout=REQUEST_TIMEOUT, verify=False)
            else:
                self.logger.warning(f"Unsupported method {method} for {path}")
                return

            detail = resp.text if resp.text else resp.reason
            self.logger.info(f"[PASS] {method} {path} -> {resp.status_code}: {detail}")
            self.results.append(EndpointResult(method, path, resp.status_code, detail))
        except Exception as e:
            self.logger.error(f"[ERROR] {method} {path} -> {e}")
            self.results.append(EndpointResult(method, path, 0, str(e)))

    def _print_summary(self) -> int:
        """Print a simple test summary."""
        total = len(self.results)
        passed = sum(1 for r in self.results if 200 <= r.status_code < 400)
        failed = sum(1 for r in self.results if r.status_code >= 400 or r.status_code == 0)

        self.logger.info("="*60)
        self.logger.info("SMOKE TEST SUMMARY")
        self.logger.info("="*60)
        self.logger.info(f"Total endpoints tested: {total}")
        self.logger.info(f"Passed (2xx/3xx): {passed}")
        self.logger.info(f"Failed (4xx/5xx/network): {failed}")
        self.logger.info("="*60)

        return 0 if failed == 0 else 1

# -----------------------------
# CLI Entry Point
# -----------------------------
def parse_args():
    parser = argparse.ArgumentParser(description="Simplified API Smoke Test")
    parser.add_argument("base_url", help="Base URL of the API (e.g., http://localhost:8080)")
    parser.add_argument("--service-name", default="", help="Service name to prepend to API paths")
    parser.add_argument("--header", action="append", dest="headers", 
                       help="Custom header in format 'Key=Value'. Can be used multiple times.")
    return parser.parse_args()

def parse_headers(header_list):
    """Parse list of 'Key=Value' strings into dictionary."""
    headers = {}
    if header_list:
        for header in header_list:
            if "=" in header:
                key, value = header.split("=", 1)
                headers[key.strip()] = value.strip()
            else:
                print(f"Warning: Invalid header format '{header}'. Expected 'Key=Value'")
    return headers

def main():
    args = parse_args()
    headers = parse_headers(args.headers)
    smoke_test = SmokeTest(args.base_url, args.service_name, headers)
    return smoke_test.run()

if __name__ == "__main__":
    exit(main())