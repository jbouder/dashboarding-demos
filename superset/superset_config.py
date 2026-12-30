"""Superset config for the demo. Shared by the web app, MCP server and setup."""

import os

SECRET_KEY = os.environ["SUPERSET_SECRET_KEY"]
SQLALCHEMY_DATABASE_URI = os.environ["SUPERSET_METADATA_URL"]

# No Redis here. In-process caches are fine for one user.
CACHE_CONFIG = {"CACHE_TYPE": "SimpleCache", "CACHE_DEFAULT_TIMEOUT": 300}
DATA_CACHE_CONFIG = {"CACHE_TYPE": "SimpleCache", "CACHE_DEFAULT_TIMEOUT": 60}
RATELIMIT_STORAGE_URI = "memory://"

FEATURE_FLAGS = {"DRILL_TO_DETAIL": True, "DRILL_BY": True}

# Local only: lets scripts/superset_assets.py call the REST API with a token.
WTF_CSRF_ENABLED = False

# --- MCP server ------------------------------------------------------------
# Every MCP tool runs as this user. The demo uses the admin so an agent can
# build charts. For shared use, give it a limited account and turn on auth.
MCP_DEV_USERNAME = os.environ.get("SUPERSET_ADMIN_USERNAME", "admin")
MCP_AUTH_ENABLED = False
MCP_TOOL_SEARCH_CONFIG = {"enabled": False}
SUPERSET_WEBSERVER_ADDRESS = "http://superset:8088"
WEBDRIVER_BASEURL = "http://superset:8088/"
WEBDRIVER_BASEURL_USER_FRIENDLY = "http://localhost:8088/"
MCP_SERVICE_URL = "http://superset-mcp:5008"
