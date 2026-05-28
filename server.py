"""AI科普网页 - 本地服务器 + API 代理
解决浏览器 CORS 限制，代理转发 AI API 请求。
启动: python server.py
访问: http://localhost:8888
"""
import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

PORT = 8888
WEB_DIR = os.path.dirname(os.path.abspath(__file__))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def do_OPTIONS(self):
        self._cors_headers()
        self.send_response(204)
        self.end_headers()

    def do_POST(self):
        if self.path == "/api/chat":
            self._handle_chat()
        else:
            self.send_response(404)
            self.end_headers()

    def _handle_chat(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
        except Exception:
            self._json_response(400, {"error": "请求体格式错误"})
            return

        api_url = body.get("url", "").strip()
        api_key = body.get("key", "").strip()
        api_model = body.get("model", "gpt-3.5-turbo").strip()
        messages = body.get("messages", [])

        if not api_url or not api_key:
            self._json_response(400, {"error": "缺少 API 地址或 Key，请先在页面右上角配置"})
            return
        if not messages:
            self._json_response(400, {"error": "缺少 messages"})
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
            with urlopen(req, timeout=30) as resp:
                data = resp.read()
                self._cors_headers()
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(data)
        except HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            self._json_response(e.code, {"error": f"API 返回错误 {e.code}: {err_body[:300]}"})
        except URLError as e:
            self._json_response(502, {"error": f"无法连接到 API 服务器: {e.reason}"})
        except Exception as e:
            self._json_response(500, {"error": f"代理请求失败: {e}"})

    def _cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def _json_response(self, status, data):
        self._cors_headers()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def log_message(self, format, *args):
        if "/api/chat" in str(args):
            print(f"[API] {args[0]}")
        else:
            super().log_message(format, *args)


if __name__ == "__main__":
    os.chdir(WEB_DIR)
    print(f"无碍科普网页服务已启动: http://localhost:{PORT}")
    print("按 Ctrl+C 停止")
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
