#!/usr/bin/env python3
"""Build a fresh Telemax venv with PyPI downloads restricted to the WAN3 SOCKS proxy."""
import argparse
import hashlib
import os
import re
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

PROXY = "socks5h://127.0.0.1:11080"
INDEX = "https://pypi.org/simple/"
CA = "/etc/ssl/certs/ca-certificates.crt"
PIP_VERSION = "26.3.1"
SDK_VERSION = "2.5.1"
SOCKS_WHEEL = "PySocks-1.7.1-py3-none-any.whl"
SOCKS_URL = "https://files.pythonhosted.org/packages/8d/59/b4572118e098ac8e46e399a1dd0f2d85403ce8bbaad9ec79373ed6badaf9/" + SOCKS_WHEEL
PINS = {
    SOCKS_WHEEL: "2725bd0a9925919b9b51739eea5f9e2bae91e83288108a9ad338b2e3a4435ee5",
    f"pip-{PIP_VERSION}-py3-none-any.whl": "5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb",
    f"maxapi_python-{SDK_VERSION}-py3-none-any.whl": "f13dbb8f76d3f1e2be2efc042400c840cb690720e48ef6ebc1663859501b131c",
}


def clean_env(home):
    # No inherited proxy, index, CA, pip.conf, netrc or Python overrides.
    return {"HOME": str(home), "PATH": os.defpath, "LC_ALL": "C.UTF-8",
            "PIP_CONFIG_FILE": os.devnull}


def network_guard(port):
    """Defense in depth for Python sockets; not an OS-level sandbox."""
    def guard(event, args):
        if event == "socket.connect":
            address = args[1]
            if not (port and isinstance(address, tuple) and len(address) == 2
                    and address == ("127.0.0.1", port)):
                raise PermissionError("Direct network connection blocked by Telemax build policy")
        elif event in {"socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyname_ex", "socket.gethostbyaddr"}:
            if not (port and args[0] in ("127.0.0.1", b"127.0.0.1")):
                raise PermissionError("Local DNS lookup blocked by Telemax build policy")
        elif event in {"socket.sendto", "socket.sendmsg"}:
            raise PermissionError("Datagram network access blocked by Telemax build policy")
    return guard


def proxy_port(proxy):
    match = re.fullmatch(r"socks5h://127\.0\.0\.1:([1-9][0-9]{0,4})", proxy)
    if not match or int(match[1]) > 65535:
        raise ValueError("Only an explicit loopback socks5h proxy is supported")
    return int(match[1])


def sha256(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_pin(path):
    if not path.is_file() or sha256(path) != PINS[path.name]:
        raise RuntimeError(f"Wheel missing or SHA-256 mismatch: {path.name}")


def pip_run(args, env, *, port=0, capture=False):
    # Start a new interpreter for every command, including after updating pip.
    cmd = [sys.executable, "-I", str(Path(__file__).resolve()), "_pip", str(port),
           "--disable-pip-version-check", "--no-input", "--no-cache-dir", *args]
    result = subprocess.run(cmd, env=env, check=True, text=True, capture_output=capture)
    return result.stdout if capture else None


def online_options(proxy):
    return ["--proxy", proxy, "--cert", CA, "--index-url", INDEX,
            "--timeout", "60", "--retries", "3"]


def build(sdk, proxy, work, env):
    if sdk != SDK_VERSION:
        raise RuntimeError("Update the reviewed SDK wheel pin before changing SDK_VERSION")
    port = proxy_port(proxy)
    root = Path(sys.prefix)
    wheelhouse = work / "wheels"
    wheelhouse.mkdir()
    wheel = wheelhouse / SOCKS_WHEEL
    subprocess.run(["curl", "-q", "--fail", "--silent", "--show-error", "--location",
                    "--proto", "=https", "--proto-redir", "=https", "--proxy", proxy,
                    "--noproxy", "", "--cacert", CA, "--connect-timeout", "15",
                    "--max-time", "90", "--retry", "2", SOCKS_URL, "-o", str(wheel)],
                   env=env, check=True)
    verify_pin(wheel)
    pip_run(["install", "--no-index", "--no-deps", "--only-binary=:all:", str(wheel)], env)
    pip_run(["download", "--only-binary=:all:", "--dest", str(wheelhouse),
             *online_options(proxy), f"maxapi-python=={sdk}", f"pip=={PIP_VERSION}"], env, port=port)
    for name in PINS:
        verify_pin(wheelhouse / name)
    wheels = sorted(wheelhouse.glob("*.whl"))
    (root / "wheels.sha256").write_text("".join(f"{sha256(p)}  {p.name}\n" for p in wheels), encoding="utf-8")
    # No resolver/network at installation: only explicitly downloaded wheels.
    pip_run(["install", "--no-index", "--no-deps", "--only-binary=:all:", *map(str, wheels)], env)
    pip_run(["check"], env)
    manifest = pip_run(["freeze", "--all"], env, capture=True)
    (root / "requirements.installed.txt").write_text(manifest, encoding="utf-8")
    print("=== Installed components ===", flush=True)
    print(manifest, end="", flush=True)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "_pip":
        port = int(sys.argv[2])
        sys.argv = ["pip", *sys.argv[3:]]
        sys.addaudithook(network_guard(port))
        runpy.run_module("pip", run_name="__main__")
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("build", "audit"))
    parser.add_argument("--sdk", default=SDK_VERSION)
    parser.add_argument("--proxy", default=PROXY)
    args = parser.parse_args()
    port = proxy_port(args.proxy)
    if sys.prefix == sys.base_prefix:
        parser.error("Run with the target venv Python, not system Python")
    with tempfile.TemporaryDirectory(prefix="telemax-deps-") as temp:
        work = Path(temp)
        home = work / "home"
        home.mkdir(mode=0o700)
        env = clean_env(home)
        if args.mode == "build":
            build(args.sdk, args.proxy, work, env)
        else:
            pip_run(["check"], env)
            pip_run(["list", "--format=columns"], env)
            pip_run(["list", "--outdated", "--format=columns", *online_options(args.proxy)], env, port=port)


if __name__ == "__main__":
    main()
