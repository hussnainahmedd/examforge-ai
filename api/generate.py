from http.server import BaseHTTPRequestHandler

from _common import generate_paper, read_json, send_json


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            send_json(self, generate_paper(read_json(self)))
        except Exception as error:
            send_json(self, {"error": str(error)}, status=500)

    def do_GET(self):
        send_json(self, generate_paper({}))
