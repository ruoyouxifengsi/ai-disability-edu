import json
from http.server import BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


class handler(BaseHTTPRequestHandler):

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
        except Exception:
            self._reply(400, {"error": "请求体格式错误"})
            return

        api_url = body.get("url", "").strip()
        api_key = body.get("key", "").strip()
        api_model = body.get("model", "gpt-3.5-turbo").strip()
        messages = body.get("messages", [])

        if not api_url or not api_key:
            self._reply(400, {"error": "缺少 API 地址或 Key"})
            return
        if not messages:
            self._reply(400, {"error": "缺少 messages"})
            return

        payload = json.dumps({
            "model": api_model,
            "messages": messages,
            "max_tokens": 300,
            "temperature": 0.7
        }).encode("utf-8")

        req = Request(api_url, data=payload, headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        })

        try:
            with urlopen(req, timeout=25) as resp:
                data = resp.read()
                self.send_response(200)
                self._cors()
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(data)
        except HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            self._reply(e.code, {"error": f"API 错误 {e.code}: {err_body[:300]}"})
        except URLError as e:
            self._reply(502, {"error": f"无法连接 API: {e.reason}"})
        except Exception as e:
            self._reply(500, {"error": str(e)})

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _reply(self, status, data):
        self.send_response(status)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
