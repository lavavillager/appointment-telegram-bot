#!/usr/bin/env bash
set -e

# Ждём доступности PostgreSQL
echo "Ожидание PostgreSQL на ${POSTGRES_HOST:-db}:${POSTGRES_PORT:-5432}..."
python - <<'PY'
import os, time, socket
host = os.getenv("POSTGRES_HOST", "db")
port = int(os.getenv("POSTGRES_PORT", "5432"))
for _ in range(60):
    try:
        with socket.create_connection((host, port), timeout=2):
            break
    except OSError:
        time.sleep(1)
else:
    raise SystemExit("PostgreSQL недоступен")
print("PostgreSQL доступен.")
PY

# Применяем миграции
echo "Применение миграций Alembic..."
alembic upgrade head

# Загружаем seed-данные (идемпотентно)
if [ "${RUN_SEED:-1}" = "1" ]; then
  echo "Загрузка seed-данных..."
  python -m app.seed || echo "Seed пропущен."
fi

# Запускаем переданную команду (bot или api)
exec "$@"
