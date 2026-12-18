# -*- coding: utf-8 -*-
"""
proxy_sweep.py — 200 出口 IP 池工具（ZC--24-CloudPhoneWebTest）

池规格：192.168.0.254 SOCKS5，port = 51000 + n*10，n=1..200（us001..us200）。
零第三方依赖，只用系统 curl.exe（Windows 自带）。

用法：
  python scripts/proxy_sweep.py pool                             # 生成 config/proxy-pool.json
  python scripts/proxy_sweep.py probe [--sample N] [--workers K] # 探每口出口IP → out/probe_<date>.csv
  python scripts/proxy_sweep.py sweep --url URL [--sample N] [--workers K]
                                                                 # 每出口测URL → out/sweep_<date>.csv
"""
import argparse
import csv
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
POOL_JSON = ROOT / "config" / "proxy-pool.json"
OUT = ROOT / "out"

HOST = "192.168.0.254"
BASE_PORT = 51000
STEP = 10
COUNT = 200
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def tag(n: int) -> str:
    return f"us{n:03d}"


def port(n: int) -> int:
    return BASE_PORT + n * STEP


def gen_pool() -> None:
    entries = [{"tag": tag(n), "host": HOST, "port": port(n)} for n in range(1, COUNT + 1)]
    POOL_JSON.parent.mkdir(parents=True, exist_ok=True)
    POOL_JSON.write_text(json.dumps({
        "host": HOST,
        "formula": "port = 51000 + n*10, n=1..200 (us001..us200)",
        "verified": "2026-12-19: us001=38.55.162.135 us002=38.55.163.145 "
                    "us199=38.55.160.157 us200=38.55.166.130",
        "entries": entries,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {POOL_JSON} ({len(entries)} entries)")


def load_pool():
    if POOL_JSON.exists():
        return json.loads(POOL_JSON.read_text(encoding="utf-8"))["entries"]
    print(f"[warn] {POOL_JSON.name} 不存在，按公式内存生成（先跑 pool 落盘）")
    return [{"tag": tag(n), "host": HOST, "port": port(n)} for n in range(1, COUNT + 1)]


def curl(ph: str, pp: int, url: str, extra=None):
    cmd = ["curl.exe", "-s", "--socks5-hostname", f"{ph}:{pp}",
           "--max-time", "25", "-A", UA]
    if extra:
        cmd += extra
    cmd.append(url)
    return subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def probe(e):
    p = curl(e["host"], e["port"], "https://api.ipify.org")
    ip = (p.stdout or "").strip()
    return {"tag": e["tag"], "proxy": f"{e['host']}:{e['port']}",
            "exit_ip": ip if ip else f"FAIL(rc={p.returncode})"}


def sweep(e, url):
    w = "%{http_code}\t%{time_total}\t%{time_starttransfer}\t%{size_download}\t%{num_redirects}\t%{url_effective}"
    p = curl(e["host"], e["port"], url, ["-o", "NUL", "-w", w, "-L"])
    row = {"tag": e["tag"], "proxy": f"{e['host']}:{e['port']}", "url": url}
    keys = ["http_code", "time_total_s", "ttfb_s", "size_bytes", "redirects", "url_effective"]
    for k, v in zip(keys, (p.stdout or "").split("\t")):
        row[k] = v.strip()
    if p.returncode != 0:
        row["curl_rc"] = str(p.returncode)
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["pool", "probe", "sweep"])
    ap.add_argument("--url", default=None)
    ap.add_argument("--sample", type=int, default=0, help="只取前 N 口（0=全部）")
    ap.add_argument("--workers", type=int, default=20)
    a = ap.parse_args()

    if a.mode == "pool":
        gen_pool()
        return

    entries = load_pool()
    if a.sample:
        entries = entries[:a.sample]

    if a.mode == "sweep":
        if not a.url:
            ap.error("sweep 需要 --url")
        fn = lambda e: sweep(e, a.url)
    else:
        fn = probe

    OUT.mkdir(exist_ok=True)
    rows = []
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for r in ex.map(fn, entries):
            rows.append(r)
            print(f"  {r['tag']} {r.get('proxy')} -> {r.get('exit_ip') or r.get('http_code', '')}")

    out = OUT / f"{a.mode}_{date.today():%Y%m%d}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        wtr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wtr.writeheader()
        wtr.writerows(rows)
    print(f"wrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    main()