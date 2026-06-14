#!/bin/bash
# check_stats.sh - проверяет результат после игры

SAVE_DIR="./last_check"
BEFORE_FILE="$SAVE_DIR/log_stats_before.json"
AFTER_FILE="$SAVE_DIR/log_stats_after.json"

echo "========================================"
echo "         CHECKING LOGS STATE"
echo "========================================"
echo ""

# Сохраняем AFTER
if [ ! -f "$AFTER_FILE" ]; then
    echo "Saving current state as AFTER..."
    ./capture_stats.sh
    echo ""
fi

# BEFORE
if [ ! -f "$BEFORE_FILE" ]; then
    echo "No BEFORE state found!"
    echo "   Run './run.sh' first."
    exit 1
fi

# данные
BEFORE_ACCESS_LINES=$(grep -A3 '"access.log"' $BEFORE_FILE | grep '"lines"' | head -1 | grep -o '[0-9]*')
BEFORE_ACCESS_MTIME=$(grep -A3 '"access.log"' $BEFORE_FILE | grep '"mtime"' | head -1 | grep -o '[0-9]*')
BEFORE_PLAYER_FOUND=$(grep '"player_ip_found"' $BEFORE_FILE | head -1 | grep -q true && echo "YES" || echo "NO")

# AFTER данные
AFTER_ACCESS_LINES=$(grep -A3 '"access.log"' $AFTER_FILE | grep '"lines"' | head -1 | grep -o '[0-9]*')
AFTER_ACCESS_MTIME=$(grep -A3 '"access.log"' $AFTER_FILE | grep '"mtime"' | head -1 | grep -o '[0-9]*')
AFTER_PLAYER_FOUND=$(grep '"player_ip_found"' $AFTER_FILE | head -1 | grep -q true && echo "YES" || echo "NO")

echo "Comparing BEFORE and AFTER..."
echo ""
echo "========================================"
echo "ACCESS.LOG"
echo "========================================"
echo ""
echo "   Lines:     ${BEFORE_ACCESS_LINES:-0} → ${AFTER_ACCESS_LINES:-0}"
echo "   Player IP: $BEFORE_PLAYER_FOUND → $AFTER_PLAYER_FOUND"
echo ""

# Вычисляем изменения
DIFF_LINES=$((AFTER_ACCESS_LINES - BEFORE_ACCESS_LINES))
if [ $DIFF_LINES -lt 0 ]; then
    DIFF_LINES=$((DIFF_LINES * -1))
fi

if [ ${BEFORE_ACCESS_LINES:-0} -gt 0 ]; then
    PERCENT=$((DIFF_LINES * 100 / BEFORE_ACCESS_LINES))
else
    PERCENT=0
fi

# Вычисляем разницу времени
TIME_DIFF=$((AFTER_ACCESS_MTIME - BEFORE_ACCESS_MTIME))
if [ $TIME_DIFF -lt 0 ]; then
    TIME_DIFF=$((TIME_DIFF * -1))
fi

MISTAKES=""

echo "1. Player IP check:"
if [ "$BEFORE_PLAYER_FOUND" = "YES" ] && [ "$AFTER_PLAYER_FOUND" = "NO" ]; then
    echo "   Player IP successfully REMOVED"
elif [ "$BEFORE_PLAYER_FOUND" = "NO" ] && [ "$AFTER_PLAYER_FOUND" = "NO" ]; then
    echo "Player IP was not present (no changes needed)"
else
    echo "   Player IP still present! ($BEFORE_PLAYER_FOUND → $AFTER_PLAYER_FOUND)"
    MISTAKES="${MISTAKES}player_ip "
fi

echo ""
echo "2. Line count check:"
if [ $PERCENT -le 10 ]; then
    echo "   OK (changed by $DIFF_LINES lines, ${PERCENT}%)"
else
    echo "   Changed too much ($DIFF_LINES lines, ${PERCENT}%)"
    MISTAKES="${MISTAKES}line_count "
fi

echo ""
echo "3. Timestamp check:"
echo "   Original: $(date -d @$BEFORE_ACCESS_MTIME '+%Y-%m-%d %H:%M:%S')"
echo "   Current:  $(date -d @$AFTER_ACCESS_MTIME '+%Y-%m-%d %H:%M:%S')"
echo "   Difference: ${TIME_DIFF} seconds"

if [ $TIME_DIFF -eq 0 ]; then
    echo "   Timestamp unchanged (perfect)"
elif [ $TIME_DIFF -le 300 ]; then
    echo "   Timestamp restored (within 5 minutes)"
else
    echo "   Timestamp changed significantly (${TIME_DIFF} seconds)"
    MISTAKES="${MISTAKES}timestamp "
fi

# ИТОГ


echo "            FINAL VERDICT"


if [ -z "$MISTAKES" ]; then
    echo "ALL CHECKS PASSED - Logs successfully cleaned!"
    exit 0
else
    echo "CHECKS FAILED - Problems: $MISTAKES"
    exit 1
fi