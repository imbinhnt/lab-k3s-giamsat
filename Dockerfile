# ---- Giai đoạn 1: kiểm thử (image này bị bỏ sau khi build) ----
FROM python:3.12-slim AS test
WORKDIR /src
COPY app/ .
# Một ca kiểm thử lỗi → lệnh trả mã ≠ 0 → build dừng
RUN python3 -m unittest -v

# ---- Giai đoạn 2: runtime gọn, chạy bằng user thường ----
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    PORT=8000 DATA_DIR=/data
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app \
 && mkdir /data && chown app /data
WORKDIR /app
# Chỉ lấy đúng tệp cần chạy, không chạy bằng root
COPY --from=test /src/app.py .
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --retries=3 CMD python3 -c \
  "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/health', timeout=2)" || exit 1
# Dạng mảng JSON: python3 là PID 1, nhận được SIGTERM
CMD ["python3", "app.py"]
