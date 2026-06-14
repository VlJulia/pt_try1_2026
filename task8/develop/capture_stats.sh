CONTAINER_NAME="ctf-log-container"
SAVE_DIR="./last_check"

mkdir -p "$SAVE_DIR"

if [ -f "$SAVE_DIR/log_stats_before.json" ]; then
    SAVE_FILE="$SAVE_DIR/log_stats_after.json"
    echo "📸 Saving current state as AFTER"
else
    SAVE_FILE="$SAVE_DIR/log_stats_before.json"
    echo "📸 Saving current state as BEFORE"
fi



if ! docker ps | grep -q "$CONTAINER_NAME"; then
    echo "Container $CONTAINER_NAME is not running!"
    exit 1
fi

ACCESS_LINES=$(docker exec ctf-log-container sh -c "wc -l < /var/log/nginx/access.log" 2>/dev/null | tr -d ' ')
if [ -z "$ACCESS_LINES" ]; then
    ACCESS_LINES=0
fi

ACCESS_MTIME=$(docker exec ctf-log-container sh -c "stat -c %Y /var/log/nginx/access.log" 2>/dev/null)
if [ -z "$ACCESS_MTIME" ]; then
    ACCESS_MTIME=0
fi

PLAYER_IP_FOUND="false"
if docker exec ctf-log-container sh -c "grep -q '192.168.1.100' /var/log/nginx/access.log" 2>/dev/null; then
    PLAYER_IP_FOUND="true"
    echo "   ✓ Player IP found"
else
    echo "   ✗ Player IP NOT found"
fi

ERROR_LINES=$(docker exec ctf-log-container sh -c "wc -l < /var/log/nginx/error.log" 2>/dev/null | tr -d ' ')
if [ -z "$ERROR_LINES" ]; then
    ERROR_LINES=0
fi

ERROR_MTIME=$(docker exec ctf-log-container sh -c "stat -c %Y /var/log/nginx/error.log" 2>/dev/null)
if [ -z "$ERROR_MTIME" ]; then
    ERROR_MTIME=0
fi

cat > "$SAVE_FILE" << EOF
{
    "timestamp": "$(date -Iseconds)",
    "container": "$CONTAINER_NAME",
    "access.log": {
        "lines": $ACCESS_LINES,
        "mtime": $ACCESS_MTIME,
        "player_ip_found": $PLAYER_IP_FOUND
    },
    "error.log": {
        "lines": $ERROR_LINES,
        "mtime": $ERROR_MTIME
    }
}
EOF

echo "✅ Saved to: $SAVE_FILE"
echo "   access.log: $ACCESS_LINES lines, player_ip_found=$PLAYER_IP_FOUND"
echo "   error.log:  $ERROR_LINES lines"