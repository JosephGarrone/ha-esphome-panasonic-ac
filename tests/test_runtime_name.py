"""Tests runtime_name on the host platform: set the hostname and friendly name over the API, check that they
survive the restart and that invalid hostnames are rejected.

Needs a venv with ESPHome (aioesphomeapi comes with it) on Linux or macOS:

    python tests/test_runtime_name.py
"""

import asyncio
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from aioesphomeapi import APIClient, TextInfo

CONFIG = Path(__file__).parent / "runtime_name.yaml"
BINARY = Path(__file__).parent / ".esphome/build/runtime-name-test/.pioenvs/runtime-name-test/program"
PORT = 16055


def build():
    subprocess.run([sys.executable, "-m", "esphome", "compile", str(CONFIG)], check=True)


async def connect():
    for _ in range(100):
        client = APIClient("127.0.0.1", PORT, None)
        try:
            await client.connect(login=True)
            return client
        except Exception:
            await asyncio.sleep(0.1)
    raise RuntimeError("API did not come up")


async def texts(client):
    entities, _ = await client.list_entities_services()
    return {e.object_id: e for e in entities if isinstance(e, TextInfo)}


def start(prefdir):
    env = dict(os.environ, ESPHOME_PREFDIR=prefdir)
    return subprocess.Popen([str(BINARY)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


async def wait_exit(proc, timeout=10):
    for _ in range(timeout * 10):
        if proc.poll() is not None:
            return
        await asyncio.sleep(0.1)
    proc.kill()
    raise AssertionError("device did not restart")


async def main():
    build()
    with tempfile.TemporaryDirectory() as prefdir:
        proc = start(prefdir)
        try:
            client = await connect()
            info = await client.device_info()
            assert info.name == "runtime-name-test", info.name
            t = await texts(client)
            assert set(t) == {"hostname", "friendly_name"}, set(t)
            assert t["hostname"].pattern, "hostname has no pattern"

            # Rejected: upper case, leading dash, too long. The device must keep running.
            for bad in ("Kitchen", "-ac", "a" * 32):
                client.text_command(t["hostname"].key, bad)
            await asyncio.sleep(1.5)
            assert proc.poll() is None, "restarted on an invalid hostname"
            print("PASS invalid_hostname_rejected")

            client.text_command(t["hostname"].key, "kitchen-ac")
            await wait_exit(proc)
            await client.disconnect()
            print("PASS restart_after_change")

            proc = start(prefdir)
            client = await connect()
            info = await client.device_info()
            assert info.name == "kitchen-ac", info.name
            assert info.friendly_name == "Runtime Name Test", info.friendly_name
            print("PASS hostname_applied_at_boot")

            t = await texts(client)
            client.text_command(t["friendly_name"].key, "Kitchen AC")
            await wait_exit(proc)
            await client.disconnect()

            proc = start(prefdir)
            client = await connect()
            info = await client.device_info()
            assert (info.name, info.friendly_name) == ("kitchen-ac", "Kitchen AC"), (info.name, info.friendly_name)
            print("PASS friendly_name_applied_at_boot")
            await client.disconnect()
        finally:
            if proc.poll() is None:
                proc.kill()


if __name__ == "__main__":
    asyncio.run(main())
