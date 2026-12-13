from http.server import BaseHTTPRequestHandler

from _common import failure_test, send_json


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            send_json(self, failure_test())
        except Exception as error:
            send_json(self, {"error": str(error)}, status=500)

    def do_GET(self):
        self.do_POST()
