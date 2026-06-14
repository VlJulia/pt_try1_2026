CONTAINER_NAME="ctf-log-container"
STATS_FILE="original_stats.json"

echo "pturing original stats from container..."

docker exec $CONTAINER_NAME bash -c "
cat > /tmp/stats.json << EOF
{
    \"captured_at\": \"$(date -Iseconds)\",
    \"access.log\": {
        \"mtime\": $(stat -c %Y /var/log/nginx/access.log 2>/dev/null || echo 0),
        \"size\": $(stat -c %s /var/log/nginx/access.log 2>/dev/null || echo 0),
        \"lines\": $(wc -l < /var/log/nginx/access.log 2>/dev/null || echo 0),
        \"md5\": \"$(md5sum /var/log/nginx/access.log 2>/dev/null | cut -d' ' -f1)\"
    },
    \"error.log\": {
        \"mtime\": $(stat -c %Y /var/log/nginx/error.log 2>/dev/null || echo 0),
        \"size\": $(stat -c %s /var/log/nginx/error.log 2>/dev/null || echo 0),
        \"lines\": $(wc -l < /var/log/nginx/error.log 2>/dev/null || echo 0),
        \"md5\": \"$(md5sum /var/log/nginx/error.log 2>/dev/null | cut -d' ' -f1)\"
    }
}
EOF
"

docker cp $CONTAINER_NAME:/tmp/stats.json $STATS_FILE

echo "Stats saved to $STATS_FILE"
cat $STATS_FILE