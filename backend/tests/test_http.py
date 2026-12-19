import io
import json
import unittest
from unittest.mock import Mock
from serve import Server
from backend.tests.test_core import BASE


class HTTP(unittest.TestCase):
    def send(self,path,body=None,host="Host: 127.0.0.1:8080\r\n"):
        sock=Mock()
        payload=json.dumps(body).encode() if body else b""
        verb="POST" if body else "GET"
        raw=f"{verb} {path} HTTP/1.0\r\n{host}Content-Type: application/json\r\nContent-Length: {len(payload)}\r\n\r\n".encode()
        sock.makefile.return_value=io.BytesIO(raw+payload)
        Server(sock,("127.0.0.1",1234),Mock(server_port=8080))
        return b"".join(args.args[0] for args in sock.sendall.call_args_list).split(b"\r\n\r\n",1)

    def test_simulation(self):
        header,body=self.send("/api/simulate",dict(BASE,delay=150))
        self.assertIn(b"200 OK",header)
        self.assertEqual(json.loads(body)["margin"],-15)

    def test_station(self):
        _,body=self.send("/api/stations?q=howrah")
        self.assertEqual(list(json.loads(body)),["HWH"])

    def test_invalid(self):
        header,_=self.send("/api/risk/calculate",{"invalid":1})
        self.assertIn(b"400 Bad Request",header)

    def test_require_one_loopback_host_on_bound_port(self):
        for host in ["", "Host: localhost:9090\r\n",
                     "Host: 127.0.0.1:8080\r\nHost: localhost:8080\r\n",
                     "Host: 127.0.0.1:8080\r\nOrigin: http://other.invalid\r\n"]:
            with self.subTest(host=host):
                header, _ = self.send("/api/health", host=host)
                self.assertIn(b"403 Forbidden", header)
        header, _ = self.send("/api/health", host="Host: localhost:8080\r\n")
        self.assertIn(b"200 OK", header)
