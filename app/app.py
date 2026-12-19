"""diem-sv: API tra cứu điểm sinh viên tối giản (chỉ dùng thư viện chuẩn).

Biến môi trường:
  HOST      địa chỉ lắng nghe (mặc định 0.0.0.0 – mọi giao diện)
  PORT      cổng lắng nghe (mặc định 8000)
  DATA_DIR  thư mục chứa CSDL SQLite (mặc định ./data)
  APP_ENV   tên môi trường hiển thị ở /health (mặc định dev)
"""

import json
import logging
import os
import random
import signal
import sqlite3
import sys
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))
DATA_DIR = os.environ.get("DATA_DIR", "./data")
APP_ENV = os.environ.get("APP_ENV", "dev")
SLOW_MS = int(os.environ.get("SLOW_MS", "0"))  # mô phỏng chậm (lab giám sát)
ERR_RATE = float(os.environ.get("ERR_RATE", "0"))  # mô phỏng lỗi 5xx (lab giám sát)
DB_PATH = os.path.join(DATA_DIR, "diem.db")


# Log ra stdout để "docker logs" đọc được (12-factor: log là luồng sự kiện)
class JsonFmt(logging.Formatter):
    """Log có cấu trúc: mỗi dòng một đối tượng JSON."""

    def format(self, r):
        d = {
            "ts": self.formatTime(r, "%Y-%m-%dT%H:%M:%S"),
            "level": r.levelname,
            "msg": r.getMessage(),
        }
        d.update(getattr(r, "extra", {}))
        return json.dumps(d, ensure_ascii=False)


_h = logging.StreamHandler(sys.stdout)
_h.setFormatter(JsonFmt())
logging.basicConfig(level=logging.INFO, handlers=[_h])
log = logging.getLogger("diem-sv")


# --- Chỉ số Prometheus (định dạng text exposition, không cần thư viện ngoài) ---
_REQ = Counter()  # (method, path, code) -> số yêu cầu
_REQ_LOCK = threading.Lock()
BUCKETS = (0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0)
_HIST = {}  # path -> [đếm theo bucket..., +Inf, tổng thời gian]


def observe(path, sec):
    with _REQ_LOCK:
        h = _HIST.setdefault(path, [0] * (len(BUCKETS) + 2))
        for i, b in enumerate(BUCKETS):
            if sec <= b:
                h[i] += 1
        h[len(BUCKETS)] += 1
        h[-1] += sec


def metrics_text():
    lines = [
        "# HELP diemsv_http_requests_total Tong so yeu cau HTTP",
        "# TYPE diemsv_http_requests_total counter",
    ]
    with _REQ_LOCK:
        for (m, path, code), n in sorted(_REQ.items()):
            lines.append(
                f'diemsv_http_requests_total{{method="{m}",path="{path}",code="{code}"}} {n}'
            )
        lines += [
            "# HELP diemsv_http_request_duration_seconds Thoi gian xu ly yeu cau",
            "# TYPE diemsv_http_request_duration_seconds histogram",
        ]
        for path, h in sorted(_HIST.items()):
            for i, b in enumerate(BUCKETS):
                lines.append(
                    f'diemsv_http_request_duration_seconds_bucket{{path="{path}",le="{b}"}} {h[i]}'
                )
            n = h[len(BUCKETS)]
            lines.append(
                f'diemsv_http_request_duration_seconds_bucket{{path="{path}",le="+Inf"}} {n}'
            )
            lines.append(
                f'diemsv_http_request_duration_seconds_sum{{path="{path}"}} {h[-1]:.6f}'
            )
            lines.append(
                f'diemsv_http_request_duration_seconds_count{{path="{path}"}} {n}'
            )
    with db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM diem").fetchone()[0]
    lines += [
        "# HELP diemsv_diem_records So ban ghi diem trong CSDL",
        "# TYPE diemsv_diem_records gauge",
        f"diemsv_diem_records {total}",
    ]
    return "\n".join(lines) + "\n"


def db():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS diem ("
        "mssv TEXT PRIMARY KEY, ho_ten TEXT NOT NULL, diem REAL NOT NULL)"
    )
    return conn


def xep_loai(d):
    if d >= 8.5:
        return "Giỏi"
    if d >= 7.0:
        return "Khá"
    if d >= 5.0:
        return "Trung bình"
    return "Yếu"


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        path = self.path if self.path in ("/health", "/api/diem") else "other"
        sec = time.perf_counter() - self._t0
        with _REQ_LOCK:
            _REQ[(self.command, path, str(code))] += 1
        observe(path, sec)
        # trace_id lấy từ header W3C traceparent (nếu có) để nối log với trace
        tp = self.headers.get("traceparent", "")
        tid = tp.split("-")[1] if tp.count("-") == 3 else None
        log.info(
            "request",
            extra={
                "extra": {
                    "method": self.command,
                    "path": self.path,
                    "code": code,
                    "ms": round(sec * 1000, 1),
                    "client": self.client_address[0],
                    "trace_id": tid,
                }
            },
        )
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Served-By", os.environ.get("HOSTNAME", "local"))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):  # đã ghi log JSON trong _send
        pass

    def handle_one_request(self):
        self._t0 = time.perf_counter()
        return super().handle_one_request()

    def do_GET(self):
        if self.path == "/metrics":
            data = metrics_text().encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            return self.wfile.write(data)
        if self.path == "/health":
            return self._send(200, {"status": "ok", "env": APP_ENV})
        if self.path == "/api/diem":
            if SLOW_MS:
                time.sleep(random.uniform(0, 2 * SLOW_MS) / 1000)
            if random.random() < ERR_RATE:
                return self._send(500, {"error": "loi mo phong"})
            with db() as conn:
                rows = conn.execute(
                    "SELECT mssv, ho_ten, diem FROM diem ORDER BY mssv"
                ).fetchall()
            return self._send(
                200,
                [
                    {"mssv": m, "ho_ten": h, "diem": d, "xep_loai": xep_loai(d)}
                    for m, h, d in rows
                ],
            )
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/diem":
            return self._send(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            item = json.loads(self.rfile.read(length))
            diem = float(item["diem"])
            if not 0 <= diem <= 10:
                raise ValueError("diem ngoài [0, 10]")
            with db() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO diem VALUES (?, ?, ?)",
                    (str(item["mssv"]), str(item["ho_ten"]), diem),
                )
        except (KeyError, ValueError, json.JSONDecodeError) as exc:
            log.warning("Dữ liệu không hợp lệ: %s", exc)
            return self._send(400, {"error": str(exc)})
        return self._send(201, {"mssv": item["mssv"], "xep_loai": xep_loai(diem)})


def _tat_an_toan(signum, _frame):
    # docker stop gửi SIGTERM tới PID 1 → thoát sạch thay vì bị SIGKILL sau 10 giây
    log.info("Nhận tín hiệu %s, dừng diem-sv", signal.Signals(signum).name)
    sys.exit(0)


def main():
    signal.signal(signal.SIGTERM, _tat_an_toan)  # đăng ký
    db().close()
    log.info("diem-sv khởi động: env=%s port=%s db=%s", APP_ENV, PORT, DB_PATH)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
