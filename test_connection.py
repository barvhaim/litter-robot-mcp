"""
Test connection to Litter-Robot API using pylitterbot.

This script attempts to authenticate and fetch robot information
to verify that the credentials in .env are working correctly.
"""

import asyncio
import os
from pylitterbot import Account


async def test_connection():
    """Test connection to Litter-Robot API"""

    # Load credentials from environment
    username = os.getenv("LITTER_ROBOT_USERNAME") or os.getenv("LITTER_ROBOT_EMAIL")
    password = os.getenv("LITTER_ROBOT_PASSWORD")

    if not username or not password:
        print("❌ Error: Missing credentials!")
        print(
            "Please set LITTER_ROBOT_USERNAME (or LITTER_ROBOT_EMAIL) and LITTER_ROBOT_PASSWORD in .env file"
        )
        return

    print("🔌 Attempting to connect to Litter-Robot API...")
    print(f"   Username: {username}")

    account = Account()

    try:
        # Connect and load robots
        await account.connect(username=username, password=password, load_robots=True)

        print("✅ Successfully connected!")
        print(f"\n📊 Found {len(account.robots)} robot(s):\n")

        # Display information about each robot
        for robot in account.robots:
            print(f"  🤖 {robot.name}")
            print(f"     Serial: {robot.serial}")
            print(f"     Model: {robot.model}")
            print(f"     Status: {robot.status}")
            print(f"     Online: {robot.is_online}")

            if robot.is_online:
                print(f"     Litter Level: {robot.litter_level}%")
                print(f"     Waste Drawer: {robot.waste_drawer_level}%")
                print(f"     Clean Cycle Wait Time: {robot.clean_cycle_wait_time_minutes} min")
                print(f"     Night Light Mode: {robot.night_light_mode}")
                print(f"     Panel Lock: {'Enabled' if robot.panel_lock_enabled else 'Disabled'}")

            print()

        # Get activity history for the first robot (if any)
        if account.robots:
            first_robot = account.robots[0]
            print(f"\n📜 Recent activity for {first_robot.name}:")
            activities = await first_robot.get_activity_history(limit=5)

            if activities:
                for activity in activities:
                    # Activity objects have attributes, not dictionary keys
                    timestamp = getattr(activity, "timestamp", "Unknown time")
                    value_string = getattr(activity, "valueString", None)
                    state_string = getattr(activity, "stateString", None)
                    action = value_string or state_string or "Unknown action"
                    print(f"   - {timestamp}: {action}")
            else:
                print("   No recent activity found")

    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\nPossible issues:")
        print("  - Incorrect username or password")
        print("  - Network connection problem")
        print("  - Litter-Robot API service unavailable")

    finally:
        # Always disconnect
        await account.disconnect()
        print("\n🔌 Disconnected from API")


if __name__ == "__main__":
    # Load environment variables from .env file
    from dotenv import load_dotenv

    load_dotenv()

    # Run the async test
    asyncio.run(test_connection())
