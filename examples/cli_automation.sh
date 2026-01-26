#!/bin/bash
# Example automation script using the Alnor CLI
# This demonstrates how to use the CLI in shell scripts for automation

set -e  # Exit on error

echo "=== Alnor Device Automation Example ==="
echo

# Check if alnor CLI is installed
if ! command -v alnor &> /dev/null; then
    echo "Error: alnor CLI not found. Install with: pip install alnor-sdk[cli]"
    exit 1
fi

# Configuration
LIVING_ROOM="living_room"
BEDROOM="bedroom"
MORNING_SPEED=60
EVENING_SPEED=40
NIGHT_SPEED=30

# Morning routine (8:00 AM)
morning_routine() {
    echo "🌅 Running morning routine..."

    # Set all devices to morning speed
    alnor control speed $LIVING_ROOM $MORNING_SPEED
    alnor control speed $BEDROOM $MORNING_SPEED

    # Set mode to AUTO
    alnor control mode $LIVING_ROOM auto

    echo "✓ Morning routine complete"
}

# Evening routine (6:00 PM)
evening_routine() {
    echo "🌆 Running evening routine..."

    # Reduce speed for evening
    alnor control speed $LIVING_ROOM $EVENING_SPEED
    alnor control speed $BEDROOM $EVENING_SPEED

    echo "✓ Evening routine complete"
}

# Night routine (10:00 PM)
night_routine() {
    echo "🌙 Running night routine..."

    # Set to low speed for night
    alnor control speed $LIVING_ROOM $NIGHT_SPEED
    alnor control speed $BEDROOM $NIGHT_SPEED

    # Set mode to AWAY
    alnor control mode $LIVING_ROOM away

    echo "✓ Night routine complete"
}

# Check device status
check_status() {
    echo "📊 Checking device status..."
    echo

    # Get living room status as JSON and parse with jq
    if command -v jq &> /dev/null; then
        STATUS=$(alnor device status $LIVING_ROOM --json)
        SPEED=$(echo $STATUS | jq -r '.speed')
        MODE=$(echo $STATUS | jq -r '.mode')

        echo "Living Room:"
        echo "  Speed: ${SPEED}%"
        echo "  Mode: $MODE"
    else
        # Fallback to simple text output
        alnor device status $LIVING_ROOM
    fi
}

# Zone control example
zone_control() {
    echo "🏠 Zone control example..."

    # Create upstairs zone if it doesn't exist
    alnor zone create upstairs 2>/dev/null || true

    # Add devices to zone
    alnor zone add upstairs $LIVING_ROOM 2>/dev/null || true
    alnor zone add upstairs $BEDROOM 2>/dev/null || true

    # Control entire zone
    alnor zone control upstairs 70

    echo "✓ Zone controlled"
}

# Monitor device for a short time
monitor_demo() {
    echo "📈 Starting monitor demo (10 seconds)..."
    echo "Press Ctrl+C to stop"

    # Monitor for 10 seconds then kill
    timeout 10 alnor monitor $LIVING_ROOM --interval 2 || true

    echo "✓ Monitor demo complete"
}

# Main menu
case "${1:-help}" in
    morning)
        morning_routine
        ;;
    evening)
        evening_routine
        ;;
    night)
        night_routine
        ;;
    status)
        check_status
        ;;
    zone)
        zone_control
        ;;
    monitor)
        monitor_demo
        ;;
    all)
        check_status
        echo
        morning_routine
        ;;
    help|*)
        echo "Usage: $0 {morning|evening|night|status|zone|monitor|all}"
        echo
        echo "Commands:"
        echo "  morning  - Run morning routine (increase speed)"
        echo "  evening  - Run evening routine (reduce speed)"
        echo "  night    - Run night routine (minimal speed)"
        echo "  status   - Check device status"
        echo "  zone     - Zone control example"
        echo "  monitor  - Monitor device for 10 seconds"
        echo "  all      - Check status and run morning routine"
        echo
        echo "Example cron setup:"
        echo "  0 8 * * * $0 morning   # 8:00 AM"
        echo "  0 18 * * * $0 evening  # 6:00 PM"
        echo "  0 22 * * * $0 night    # 10:00 PM"
        exit 1
        ;;
esac

echo
echo "Done!"
