"""Локальный агент: проверяет наличие телефона в LAN и управляет ПК."""
from __future__ import annotations

import asyncio
import hmac
import os
import platform
import re
import secrets
import socket
import subprocess

import uvicorn
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException

load_dotenv()

TOKEN = os.environ["AGENT_TOKEN"]
WAKE_MAC = os.environ["WAKE_MAC"].strip()
WAKE_TARGET = os.environ.get("WAKE_TARGET", "255.255.255.255")
WAKE_PORT = int(os.environ.get("WAKE_PORT", "9"))
PHONE_MAC = os.environ.get("PHONE_MAC", "").strip().lower().replace("-", ":")
PHONE_IP = os.environ.get("PHONE_IP", "").strip()
SYSTEM = platform.system()

# команды управления: (windows, linux)
COMMANDS = {
    "/shutdown": ("shutdown /s /t 0", "shutdown -h now"),
    "/sleep": (
        "rundll32.exe powrprof.dll,SetSuspendState 0,1,0",
        "systemctl suspend",
    ),
    "/lock": (
        "rundll32.exe user32.dll,LockWorkStation",
        "loginctl lock-session",
    ),
}

app = FastAPI(title="PC agent")


def check_token(x_agent_token: str = Header(default="")) -> None:
    if not secrets.compare_digest(x_agent_token, TOKEN):
        raise HTTPException(status_code=401, detail="bad token")


# ---------- проверка телефона в локальной сети ----------

def arp_entries() -> list[tuple[str, str]]:
    """[(ip, mac), ...] из системной ARP/neighbor-таблицы."""
    out: list[tuple[str, str]] = []
    try:
        if SYSTEM == "Windows":
            txt = subprocess.run(["arp", "-a"], capture_output=True,
                                 text=True, errors="ignore").stdout
            for line in txt.splitlines():
                mac = re.search(r'([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}', line)
                ip = re.search(r'(\d{1,3}(?:\.\d{1,3}){3})', line)
                if mac and ip:
                    out.append((ip.group(1),
                                mac.group(0).lower().replace("-", ":")))
        else:
            txt = subprocess.run(["ip", "neigh"], capture_output=True,
                                 text=True, errors="ignore").stdout
            for line in txt.splitlines():
                m = re.search(r'(\d{1,3}(?:\.\d{1,3}){3}).*?lladdr\s+'
                              r'([0-9a-f]{2}(?::[0-9a-f]{2}){5})', line)
                if m:
                    out.append((m.group(1), m.group(2)))
    except FileNotFoundError:
        pass
    return out


async def _refresh_arp() -> None:
    """Тепlicitо дёрнуть телефон, чтобы запись появилась в ARP."""
    if PHONE_IP:
        cmd = ["ping", "-n", "1", PHONE_IP] if SYSTEM == "Windows" \
            else ["ping", "-c", "1", "-W", "1", PHONE_IP]
        await asyncio.to_thread(
            subprocess.run, cmd, capture_output=True, text=True, errors="ignore")


async def phone_in_lan() -> bool:
    if not PHONE_MAC and not PHONE_IP:
        return True  # проверка отключена
    await _refresh_arp()
    entries = await asyncio.to_thread(arp_entries)
    if PHONE_MAC and any(mac == PHONE_MAC for _, mac in entries):
        return True
    if PHONE_IP and any(ip == PHONE_IP for ip, _ in entries):
        return True
    return False


# ---------- Wake-on-LAN ----------

def wake_packet(mac: str) -> bytes:
    mac_bytes = bytes.fromhex(mac.replace(":", "").replace("-", ""))
    return b"\xff" * 6 + mac_bytes * 16


async def send_wol() -> None:
    pkt = wake_packet(WAKE_MAC)

    def _send() -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            for _ in range(3):
                s.sendto(pkt, (WAKE_TARGET, WAKE_PORT))
                try:
                    s.sendto(pkt, ("255.255.255.255", WAKE_PORT))
                except OSError:
                    pass

    await asyncio.to_thread(_send)


# ---------- локальные команды ----------

async def run_local(cmd_windows: str, cmd_linux: str) -> None:
    cmd = cmd_windows if SYSTEM == "Windows" else cmd_linux
    proc = await asyncio.to_thread(
        subprocess.run, cmd, shell=True, capture_output=True, text=True)
    if proc.returncode != 0:
        raise HTTPException(status_code=500,
                            detail=f"command failed: {proc.stderr.strip()}")


# ---------- API ----------

@app.get("/health")
async def health():
    return {"ok": True, "system": SYSTEM, "phone_in_lan": await phone_in_lan()}


@app.post("/wake", dependencies=[Depends(check_token)])
async def wake():
    if not await phone_in_lan():
        raise HTTPException(
            status_code=409,
            detail="Телефон не виден в локальной сети (нет ARP-записи). "
                   "Включи Wi‑Fi на телефоне и повтори.")
    await send_wol()
    return {"ok": True, "action": "wake-on-lan sent"}


@app.post("/shutdown", dependencies=[Depends(check_token)])
async def shutdown():
    await run_local(*COMMANDS["/shutdown"])
    return {"ok": True, "action": "shutdown"}


@app.post("/sleep", dependencies=[Depends(check_token)])
async def sleep():
    await run_local(*COMMANDS["/sleep"])
    return {"ok": True, "action": "sleep"}


@app.post("/lock", dependencies=[Depends(check_token)])
async def lock():
    await run_local(*COMMANDS["/lock"])
    return {"ok": True, "action": "lock"}


def main() -> None:
    uvicorn.run(app,
                host=os.environ.get("AGENT_HOST", "0.0.0.0"),
                port=int(os.environ.get("AGENT_PORT", "8787")))


if __name__ == "__main__":
    main()