"""OrderBlock live-data backend for Kotak Neo.

Secrets come only from environment variables, never from this repo:
  NEO_CONSUMER_KEY  Trade API token from Kotak Neo app
  NEO_MOBILE_NUMBER +91xxxxxxxxxx
  NEO_UCC           client code from Neo profile
  NEO_MPIN          trading MPIN (server env only)
Login still needs a fresh 6-digit TOTP each day: POST /login {"totp":"123456"}
Then GET /quotes?tokens=1333,11536 returns live quotes via Kotak Neo SDK.
No order-placement endpoint is exposed on purpose.
"""
import os, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from neo_api_client import NeoAPI

client = None

def get_client():
    global client
    if client is None:
        key = os.environ.get("NEO_CONSUMER_KEY")
        if not key:
            raise RuntimeError("NEO_CONSUMER_KEY env var missing")
        client = NeoAPI(consumer_key=key, environment="prod")
    return client

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "https://abdullatif05.github.io")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self): self._send(204, {})
    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", ""):
            self.send_response(302)
            self.send_header("Location", "https://abdullatif05.github.io/order-block-website/")
            self.end_headers(); return
        if u.path == "/health":
            return self._send(200, {"ok": True, "broker": "kotak-neo", "logged_in": client is not None})
        if u.path == "/quotes":
            try:
                tokens = parse_qs(u.query).get("tokens", ["1333"])[0].split(",")
                data = get_client().quotes(
                    instrument_tokens=[{"instrument_token": t.strip(), "exchange_segment": "nse_cm"} for t in tokens if t.strip()],
                    quote_type="all")
                return self._send(200, {"ok": True, "data": data})
            except Exception as e:
                return self._send(502, {"ok": False, "error": str(e)})
        return self._send(404, {"ok": False, "error": "not found"})
    def do_POST(self):
        if urlparse(self.path).path != "/login":
            return self._send(404, {"ok": False, "error": "not found"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            totp = str(body.get("totp", "")).strip()
            if len(totp) != 6 or not totp.isdigit():
                return self._send(400, {"ok": False, "error": "6-digit TOTP required"})
            c = get_client()
            c.totp_login(mobile_number=os.environ["NEO_MOBILE_NUMBER"], ucc=os.environ["NEO_UCC"], totp=totp)
            c.totp_validate(mpin=os.environ["NEO_MPIN"])
            return self._send(200, {"ok": True, "message": "Kotak Neo login successful"})
        except Exception as e:
            return self._send(502, {"ok": False, "error": str(e)})
    def log_message(self, *a): pass

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8000"))), Handler).serve_forever()
