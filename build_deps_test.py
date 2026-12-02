import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build_deps as b


class BuildPolicyTests(unittest.TestCase):
    def test_isolated_environment(self):
        with patch.dict(os.environ, {"NO_PROXY": "*", "PIP_INDEX_URL": "http://wrong",
                                     "SSL_CERT_FILE": "/bad", "PYTHONPATH": "/bad"}):
            env = b.clean_env("/tmp/private")
        self.assertEqual(env["PIP_CONFIG_FILE"], os.devnull)
        self.assertEqual(set(env), {"HOME", "PATH", "LC_ALL", "PIP_CONFIG_FILE"})

    def test_only_numeric_loopback_socks5h(self):
        self.assertEqual(b.proxy_port(b.PROXY), 11080)
        for bad in ("", "socks5://127.0.0.1:11080", "socks5h://example.com:11080",
                    "socks5h://127.0.0.1:99999", "socks5h://127.0.0.1:11080/"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                b.proxy_port(bad)

    def test_guard_blocks_bypass(self):
        guard = b.network_guard(11080)
        guard("socket.connect", (None, ("127.0.0.1", 11080)))
        guard("socket.getaddrinfo", ("127.0.0.1", 11080, 0, 0, 0))
        for event, args in [("socket.connect", (None, ("1.1.1.1", 443))),
                            ("socket.connect", (None, ("127.0.0.1", 80))),
                            ("socket.getaddrinfo", ("pypi.org", 443)),
                            ("socket.sendto", (None, ("1.1.1.1", 53)))]:
            with self.subTest(event=event), self.assertRaises(PermissionError):
                guard(event, args)
        with self.assertRaises(PermissionError):
            b.network_guard(0)("socket.connect", (None, ("127.0.0.1", 11080)))

    def test_real_python_audit_hook(self):
        code = "import sys,socket,build_deps as b; sys.addaudithook(b.network_guard(11080)); socket.getaddrinfo('pypi.org',443)"
        result = subprocess.run([sys.executable, "-c", code], cwd=Path(b.__file__).parent,
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Local DNS lookup blocked", result.stderr)

    def test_bad_wheel_fails_before_install(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / b.SOCKS_WHEEL
            path.write_bytes(b"not a wheel")
            with self.assertRaises(RuntimeError):
                b.verify_pin(path)

    def test_offline_pip_command(self):
        with tempfile.TemporaryDirectory() as d:
            output = b.pip_run(["--version"], b.clean_env(d), capture=True)
        self.assertIn("pip ", output)


if __name__ == "__main__":
    unittest.main()
