import http.client
import json
import threading
from pathlib import Path

import jsonschema
import pytest

from app.server import Handler, ThreadingHTTPServer


@pytest.fixture
def api(monkeypatch):
    monkeypatch.setenv("BRAZEN_API_SECRET", "synthetic-test-value")
    monkeypatch.setenv("BRAZEN_ALLOWED_ORIGIN", "https://example.org")
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()

        def request(method, path, body=None, **headers):
            conn = http.client.HTTPConnection(*server.server_address, timeout=5)
            try:
                conn.request(method, path, body=body, headers=headers)
                response = conn.getresponse()
                return response.status, dict(response.getheaders()), response.read()
            finally:
                conn.close()

        try:
            yield request
        finally:
            server.shutdown()
            thread.join()


def test_health_and_private_routes(api):
    assert api("GET", "/api/health")[0] == 200
    assert api("POST", "/api/hash-pattern", "{}")[0] == 401
    headers = {"Authorization": "Bearer synthetic-test-value"}
    assert api("POST", "/api/hash-pattern", "[", **headers)[0] == 400
    assert api("POST", "/api/absent", "{}", **headers)[0] == 404


def test_origin_allowlist(api):
    for origin in ["https://other.example", "https://example.org"]:
        _, headers, _ = api("OPTIONS", "/api/hash-pattern", Origin=origin)
        assert headers.get("Access-Control-Allow-Origin") == (origin if origin == "https://example.org" else None)


def test_example_conforms_to_published_schema():
    schema = json.loads(Path("schemas/fit-correction-v0.1.json").read_text())
    record = json.loads(Path("examples/fit-correction.json").read_text())
    jsonschema.validate(record, schema)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate({**record, "recordId": "invalid"}, schema)


def test_authenticated_round_trip_and_invalid_tolerance(api):
    headers = {"Authorization": "Bearer synthetic-test-value"}
    pattern = json.loads(Path("examples/pattern.json").read_text())
    status, _, first = api("POST", "/api/hash-pattern", json.dumps(pattern), **headers)
    assert status == 200
    assert json.loads(first)["patternHash"] == json.loads(api("POST", "/api/hash-pattern", json.dumps(pattern), **headers)[2])["patternHash"]
    status, _, _ = api("POST", "/api/validate-fit", '{"record": {}, "toleranceFitMm": true}', **headers)
    assert status == 400
    assert api("POST", "/api/health", "{}")[0] == 401
