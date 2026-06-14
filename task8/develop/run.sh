# run.sh - полный запуск задания

set -e  # Остановка при любой ошибке

echo "Cleaning last_check directory..."

if [ -d "./last_check" ]; then
    rm -rf ./last_check/*
    echo "Cleaned ./last_check/"
else
    mkdir -p ./last_check
    echo "Created ./last_check/"
fi

echo ""

echo "Generating logs..."
if [ -f "generate_logs.py" ]; then
    python generate_logs.py
    echo "Logs generated"
else
    echo "generate_logs.py not found!"
    exit 1
fi

echo ""

echo "Starting Docker container..."

docker-compose down -v 2>/dev/null || true
docker rmi -f ctf-log-cleanup-game 2>/dev/null || true
# Запускаем новый

docker-compose up -d

echo "Container started"
echo ""

echo "Waiting for container to be ready..."


CONTAINER_NAME="ctf-log-container"

echo ""
echo "Step 4: Saving initial state (BEFORE)..."

if [ -f "capture_stats.sh" ]; then
    ./capture_stats.sh
else
    echo "capture_stats.sh not found!"
    exit 1
fi

docker exec $CONTAINER_NAME sh -c "echo '   access.log: $(wc -l < /var/log/nginx/access.log) lines'"
docker exec $CONTAINER_NAME sh -c "echo '   Contains player IP: $(grep -q 192.168.1.100 /var/log/nginx/access.log && echo YES || echo NO)'"
echo ""
echo "========================================"
echo "After player finishes, run: ./check_stats.sh"
echo "========================================"