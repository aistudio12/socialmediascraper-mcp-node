"""MIT. Real FastHTML routes/components and real MCP subprocesses, no mock."""
from __future__ import annotations
import argparse
import importlib.metadata
import json
from pathlib import Path
import socket

SOCKET_ATTEMPTS = []


def deny_connect(self, address):
    SOCKET_ATTEMPTS.append(str(address))
    raise AssertionError("No Python socket connections allowed in ASGI tests")


socket.socket.connect = deny_connect
socket.socket.connect_ex = deny_connect

from bs4 import BeautifulSoup
from starlette.testclient import TestClient
from planning_app import create_app, STATS


def result(response):
    assert response.status_code == 200, response.text
    soup = BeautifulSoup(response.text, "html.parser")
    assert not soup.select("script,link[rel=stylesheet]")
    assert soup.select_one('a[href="https://socialmediascraper.org/"]')
    return json.loads(soup.select_one("#result").get_text())


def main(args):
    app = create_app(args.node, args.cli, args.guard)
    with TestClient(app) as client:
        home = client.get("/")
        assert home.status_code == 200
        soup = BeautifulSoup(home.text, "html.parser")
        assert len(soup.select("form")) == 3
        assert not soup.select("script,link[rel=stylesheet]")
        assert not home.cookies
        assert STATS["started"] == 0
        catalog = result(client.get("/catalog"))
        assert catalog["data"]["total"] == 197
        searched = result(client.get("/catalog", params={"query": "tiktok", "limit": 1}))
        assert searched["ok"]
        inspected = result(client.get("/operation", params={"operation_id": "tiktok_profile"}))
        assert "handle" in inspected["data"]["input_schema"]["properties"]
        preview = result(client.post("/preview", data={"operation_id": "tiktok_profile", "parameters_json": '{"handle":"synthetic_example"}'}))
        assert preview["ok"] and preview["data"]["request_sent"] is False
        invalid = result(client.post("/preview", data={"operation_id": "tiktok_profile", "parameters_json": '{"unknown_parameter":"synthetic"}'}))
        assert invalid["ok"] is False
        unknown = result(client.get("/operation", params={"operation_id": "not_a_real_operation"}))
        assert unknown["ok"] is False
        before = STATS["started"]
        statuses = []
        for response in [
            client.get("/catalog", params={"limit": 26}),
            client.get("/catalog", params={"limit": "five"}),
            client.post("/preview", data={"operation_id": "tiktok_profile", "parameters_json": "[]"}),
            client.post("/preview", data={"operation_id": "tiktok_profile", "parameters_json": "malformed_synthetic_noecho"}),
            client.get("/execute_request"),
            client.get("/preview"),
        ]:
            assert response.status_code in {400, 404, 405}
            assert "malformed_synthetic_noecho" not in response.text
            statuses.append(response.status_code)
        assert STATS["started"] == before == STATS["closed"] == 6
        # Real FT rendering must escape output, not treat catalog queries as HTML.
        from planning_app import page
        from fastcore.xml import to_xml
        escaped = to_xml(page({"synthetic": "<script>alert(1)</script>"}))
        assert "<script>" not in escaped and "&lt;script&gt;" in escaped
    assert not SOCKET_ATTEMPTS
    print(json.dumps({
        "fastHtmlVersion": importlib.metadata.version("python-fasthtml"),
        "mcpVersion": importlib.metadata.version("mcp"),
        "homeForms": 3, "externalAssetTags": 0, "sessionCookie": False,
        "catalogTotal": 197, "syntheticPreview": preview,
        "negativeHttpStatuses": statuses, "ftOutputEscaped": True,
        "sessionsStarted": STATS["started"], "sessionsClosed": STATS["closed"],
        "toolCalls": STATS["tools"], "pythonSocketAttempts": 0,
        "providerCalls": 0, "modelCalls": 0, "paidCalls": 0,
        "nativeBrowserTested": False,
    }, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("node", "cli", "guard"):
        parser.add_argument("--" + name, required=True, type=Path)
    main(parser.parse_args())
