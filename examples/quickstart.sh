#!/bin/bash
# Text to video. Needs LOOPLING_API_KEY, curl and jq.
API=https://loopling.ai/v1/video/generations

# 1. Submit and keep the id
R=$(curl -s $API \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "A red tram climbs a steep street in the rain at dusk, windows glowing, the camera tracking beside it. Wheels on wet rails, soft rain.",
    "aspect_ratio": "16:9",
    "resolution": "720p",
    "duration": 5
  }')
ID=$(echo "$R" | jq -r '.id // empty')
[ -n "$ID" ] || { echo "$R"; exit 1; }

# 2. Poll every 5 seconds
while :; do
  S=$(curl -s "$API/$ID" -H "Authorization: Bearer $LOOPLING_API_KEY" | jq -r '.status // .error.message')
  case $S in queued | running) sleep 5 ;; *) break ;; esac
done
[ "$S" = succeeded ] || { echo "Generation $ID ended: $S"; exit 1; }

# 3. Download
curl -fsL "$API/$ID/content" -H "Authorization: Bearer $LOOPLING_API_KEY" -o tram.mp4
echo "Saved tram.mp4"
