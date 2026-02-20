#!/usr/bin/env bash
# Verify the deployed Neoclaw FastAPI. Usage: ./verify-api.sh https://neoclaw-api.onrender.com
set -e
BASE="${1:-}"
if [ -z "$BASE" ]; then
  echo "Usage: ./verify-api.sh <BASE_URL>"
  echo "Example: ./verify-api.sh https://neoclaw-api.onrender.com"
  exit 1
fi
echo "Checking $BASE/health ..."
curl -sf "$BASE/health" | head -c 200
echo ""
echo "Checking $BASE/analyze_message ..."
curl -sf -X POST "$BASE/analyze_message" \
  -H "Content-Type: application/json" \
  -d '{"child_id":"demo","channel_type":"chat","direction":"sent","message_text":"See you tomorrow","session_id":"s1","timestamp":"2026-02-20T10:00:00Z"}' | head -c 500
echo ""
echo "Done. If you see JSON above, the API is working."
