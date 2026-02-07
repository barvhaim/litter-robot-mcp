"""Litter-Robot MCP Server - Read-Only Implementation"""

import os
from typing import Optional
from fastmcp import FastMCP
from pylitterbot import Account
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

mcp = FastMCP("Litter-Robot 🤖")

# Global account instance
_account: Optional[Account] = None


async def get_account() -> Account:
    """Get or create the Litter-Robot account connection"""
    global _account

    if _account is None:
        username = os.getenv("LITTER_ROBOT_USERNAME") or os.getenv("LITTER_ROBOT_EMAIL")
        password = os.getenv("LITTER_ROBOT_PASSWORD")

        if not username or not password:
            raise ValueError(
                "Missing credentials. Please set LITTER_ROBOT_EMAIL and "
                "LITTER_ROBOT_PASSWORD in .env file"
            )

        _account = Account()
        await _account.connect(username=username, password=password, load_robots=True)

    return _account


def get_robot_by_serial(account: Account, serial: str):
    """Find a robot by serial number"""
    for robot in account.robots:
        if robot.serial == serial:
            return robot
    raise ValueError(f"Robot with serial {serial} not found")


@mcp.tool
async def get_robots() -> str:
    """List all Litter-Robot 4 devices on the account"""
    try:
        account = await get_account()

        if not account.robots:
            return "No robots found on this account"

        result = f"Found {len(account.robots)} robot(s):\n\n"
        for robot in account.robots:
            result += f"🤖 {robot.name}\n"
            result += f"   Serial: {robot.serial}\n"
            result += f"   Model: {robot.model}\n"
            result += f"   Status: {robot.status}\n"
            result += f"   Online: {robot.is_online}\n"
            if robot.is_online:
                result += f"   Litter Level: {robot.litter_level}%\n"
                result += f"   Waste Drawer: {robot.waste_drawer_level}%\n"
            result += "\n"

        return result.strip()
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool
async def get_robot_status(serial: str) -> str:
    """Get detailed status of a specific robot by serial number"""
    try:
        account = await get_account()
        robot = get_robot_by_serial(account, serial)

        result = f"🤖 {robot.name} ({robot.serial})\n\n"
        result += f"Status: {robot.status}\n"
        result += f"Online: {robot.is_online}\n"

        if not robot.is_online:
            result += "\n⚠️ Robot is offline"
            return result

        result += f"\n📊 Levels:\n"
        result += f"   Litter Level: {robot.litter_level}% ({robot.litter_level_state})\n"
        result += f"   Waste Drawer: {robot.waste_drawer_level}%\n"
        result += f"   Drawer Full: {robot.is_waste_drawer_full}\n"
        result += f"   Cycle Count: {robot.cycle_count}\n"
        result += f"   Cycle Capacity: {robot.cycle_capacity}\n"

        result += f"\n⚙️ Settings:\n"
        result += f"   Wait Time: {robot.clean_cycle_wait_time_minutes} minutes\n"
        result += f"   Night Light: {robot.night_light_mode} (Brightness: {robot.night_light_brightness})\n"
        result += f"   Panel Lock: {'Enabled' if robot.panel_lock_enabled else 'Disabled'}\n"
        result += f"   Sleep Mode: {'Active' if robot.is_sleeping else 'Awake'}\n"

        result += f"\n🔋 Power:\n"
        result += f"   Power Status: {robot.power_status}\n"

        if robot.pet_weight and robot.pet_weight > 0:
            result += f"\n🐱 Last Pet Weight: {robot.pet_weight} lbs\n"

        result += f"\n💾 System:\n"
        result += f"   Firmware: {robot.firmware}\n"
        result += f"   Setup Date: {robot.setup_date}\n"
        result += f"   Last Seen: {robot.last_seen}\n"

        return result
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool
async def get_activity_history(serial: str, limit: int = 10) -> str:
    """Get recent activity history for a robot"""
    try:
        account = await get_account()
        robot = get_robot_by_serial(account, serial)

        activities = await robot.get_activity_history(limit=limit)

        if not activities:
            return f"No activity history found for {robot.name} ({serial})"

        result = f"📜 Last {len(activities)} activities for {robot.name} ({serial}):\n\n"
        for activity in activities:
            timestamp = getattr(activity, "timestamp", "Unknown time")
            value_string = getattr(activity, "valueString", None)
            state_string = getattr(activity, "stateString", None)
            measure = getattr(activity, "measure", None)

            action = value_string or state_string or measure or "Activity recorded"
            result += f"   - {timestamp}: {action}\n"

        return result.strip()
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool
async def get_insights(serial: str, days: int = 7) -> str:
    """Get usage insights over a specified period (in days)"""
    try:
        account = await get_account()
        robot = get_robot_by_serial(account, serial)

        insight = await robot.get_insight(days=days)

        result = f"📊 Insights for {robot.name} ({serial}) - Last {days} days:\n\n"
        result += f"Total Cycles: {insight.total_cycles}\n"
        result += f"Average Cycles/Day: {insight.average_cycles:.1f}\n"
        result += f"Total Cat Detections: {insight.total_cat_detections}\n"

        if insight.cycle_history:
            result += f"\n📈 Daily Cycle History:\n"
            for entry in insight.cycle_history[-7:]:  # Last 7 days
                result += f"   {entry.date}: {entry.cycles} cycles\n"

        return result.strip()
    except Exception as e:
        return f"Error: {str(e)}"


@mcp.tool
async def start_clean_cycle(serial: str) -> str:
    """Start a cleaning cycle on the specified robot"""
    try:
        account = await get_account()
        robot = get_robot_by_serial(account, serial)

        if not robot.is_online:
            return f"❌ Cannot start cycle - {robot.name} ({serial}) is offline"

        success = await robot.start_cleaning()

        if success:
            return f"✅ Clean cycle started for {robot.name} ({serial})"
        else:
            return f"❌ Failed to start clean cycle for {robot.name} ({serial})"
    except Exception as e:
        return f"Error: {str(e)}"


if __name__ == "__main__":
    # Use SSE transport for compatibility with Claude Desktop
    mcp.run(transport="sse")
