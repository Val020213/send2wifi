import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
from urllib.parse import urlsplit


class StartupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.script = root / "send2wifi.py"
        shutil.copyfile(Path(__file__).with_name("send2wifi.py"), self.script)
        (root / "storage").mkdir()
        (root / "storage" / "example.txt").write_text("ready")

    def start_server(self, *args):
        server = subprocess.Popen(
            [sys.executable, str(self.script), *args],
            cwd=self.script.parent.parent, stdout=subprocess.PIPE, text=True,
        )
        self.addCleanup(server.stdout.close)
        self.addCleanup(server.wait, timeout=5)
        self.addCleanup(server.terminate)
        banner = ""
        for line in server.stdout:
            banner += line
            if "http://" in line:
                url = urlsplit(line.split()[-1])
                if not args and url.port != 25005:
                    self.assertIn("Port 25005 is busy", banner)
                return url
            if "Press Ctrl-C" in line:
                break
        self.fail("Server didn't print a LAN URL")

    def assert_download(self, url):
        self.assertNotIn(url.hostname, ("localhost", "127.0.0.1", "0.0.0.0"))
        self.assertGreater(url.port, 0)
        with closing(HTTPConnection(url.hostname, url.port, timeout=5)) as client:
            client.request("GET", "/example.txt")
            response = client.getresponse()
            self.assertEqual(response.status, 200)
            self.assertEqual(response.read(), b"ready")

    def test_second_server_uses_a_free_port_and_both_urls_work(self):
        first = self.start_server()
        second = self.start_server()
        self.assertNotEqual(second.port, 25005)
        self.assertNotEqual(first.port, second.port)
        self.assert_download(first)
        self.assert_download(second)

    def test_port_zero_prints_the_assigned_port(self):
        self.assert_download(self.start_server("-p", "0"))

    def test_busy_explicit_port_never_advertises_a_url(self):
        port = str(self.start_server("-p", "0").port)
        result = subprocess.run(
            [sys.executable, str(self.script), "-p", port],
            capture_output=True, text=True, timeout=5,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(port, result.stderr)
        self.assertNotIn("http://", result.stdout)
