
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
