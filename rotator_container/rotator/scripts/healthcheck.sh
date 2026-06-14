if [ ! -f /data/containers.db ]; then
    echo "Database not found"
    exit 1
fi

if ! pgrep -f "python.*supervisor.py"; then
    echo "Supervisor process not running"
    exit 1
fi

echo "OK"
exit 0