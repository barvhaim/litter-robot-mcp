# Litter-Robot 4 API Reference

> Extracted from [pylitterbot](https://github.com/natekspencer/pylitterbot) — a Python async library for controlling Whisker Litter-Robot devices.
> Use this as a reference for building an MCP server.

---

## Table of Contents

- [Authentication](#authentication)
- [GraphQL Endpoint](#graphql-endpoint)
- [GraphQL Data Model](#graphql-data-model)
- [Queries](#queries)
- [Mutations (Commands)](#mutations-commands)
- [Subscriptions (Realtime WebSocket)](#subscriptions-realtime-websocket)
- [Command Strings](#command-strings)
- [Status Mapping](#status-mapping)
- [Enums and Constants](#enums-and-constants)
- [Data Properties](#data-properties)
- [Activity History](#activity-history)
- [Insights](#insights)
- [Usage Example](#usage-example)
- [Dependencies](#dependencies)

---

## Authentication

Authentication is done via **AWS Cognito**:

| Parameter      | Encoded (base64)                             | Decoded                       |
|----------------|----------------------------------------------|-------------------------------|
| USER_POOL_ID   | `dXMtZWFzdC0xX3JqaE5uWlZBbQ==`             | `us-east-1_rjhNnZVAm`        |
| CLIENT_ID      | `NDU1MnVqZXUzYWljOTBuZjhxbjUzbGV2bW4=`     | `4552ujeu3aic90nf8qn53levmn`  |

### Auth Flow

1. Use `pycognito` (Python) or equivalent Cognito SDK to authenticate with username/password.
2. Receive `access_token`, `id_token`, and `refresh_token` (JWT).
3. All API requests use `Authorization: Bearer <id_token>` header.
4. Token validity is checked by decoding the JWT and verifying `exp` claim (with -30s leeway).
5. Tokens are refreshed via Cognito's `renew_access_token` when expired.

### Getting User ID

Decode the `id_token` JWT (without signature verification) and extract the `mid` field:

```python
import jwt
user_id = jwt.decode(id_token, options={"verify_signature": False, "verify_exp": False})["mid"]
```

---

## GraphQL Endpoint

All Litter-Robot 4 communication uses a single GraphQL endpoint:

```
https://lr4.iothings.site/graphql
```

Requests are `POST` with JSON body containing `query` and `variables`.

All requests require the `Authorization: Bearer <id_token>` header.

---

## GraphQL Data Model

The full LR4 data model requested in queries/subscriptions:

```graphql
{
    unitId
    name
    serial
    userId
    espFirmware
    picFirmwareVersion
    picFirmwareVersionHex
    laserBoardFirmwareVersion
    laserBoardFirmwareVersionHex
    wifiRssi
    unitPowerType
    catWeight
    displayCode
    unitTimezone
    unitTime
    cleanCycleWaitTime
    isKeypadLockout
    nightLightMode
    nightLightBrightness
    isPanelSleepMode
    panelSleepTime
    panelWakeTime
    weekdaySleepModeEnabled {
        Sunday { sleepTime wakeTime isEnabled }
        Monday { sleepTime wakeTime isEnabled }
        Tuesday { sleepTime wakeTime isEnabled }
        Wednesday { sleepTime wakeTime isEnabled }
        Thursday { sleepTime wakeTime isEnabled }
        Friday { sleepTime wakeTime isEnabled }
        Saturday { sleepTime wakeTime isEnabled }
    }
    unitPowerStatus
    sleepStatus
    robotStatus
    globeMotorFaultStatus
    pinchStatus
    catDetect
    isBonnetRemoved
    isNightLightLEDOn
    odometerPowerCycles
    odometerCleanCycles
    panelBrightnessHigh
    panelBrightnessLow
    smartWeightEnabled
    odometerEmptyCycles
    odometerFilterCycles
    isDFIResetPending
    DFINumberOfCycles
    DFILevelPercent
    isDFIFull
    DFIFullCounter
    DFITriggerCount
    litterLevel
    DFILevelMM
    isCatDetectPending
    globeMotorRetractFaultStatus
    robotCycleStatus
    robotCycleState
    weightSensor
    isOnline
    isOnboarded
    isProvisioned
    isDebugModeActive
    lastSeen
    sessionId
    setupDateTime
    isFirmwareUpdateTriggered
    firmwareUpdateStatus
    wifiModeStatus
    isUSBPowerOn
    USBFaultStatus
    isDFIPartialFull
    isLaserDirty
    surfaceType
    hopperStatus
    scoopsSavedCount
    isHopperRemoved
    optimalLitterLevel
    litterLevelPercentage
    litterLevelState
}
```

---

## Queries

### Get All LR4 Robots for a User

```graphql
query GetLR4($userId: String!) {
    getLitterRobot4ByUser(userId: $userId) {
        # ... full model fields above
    }
}
```

**Variables:** `{ "userId": "<user_id>" }`

### Get a Single LR4 by Serial

```graphql
query GetLR4($serial: String!) {
    getLitterRobot4BySerial(serial: $serial) {
        # ... full model fields above
    }
}
```

**Variables:** `{ "serial": "<serial_number>" }`

### Get Activity History

```graphql
query GetLR4Activity(
    $serial: String!
    $startTimestamp: String
    $endTimestamp: String
    $limit: Int
    $consumer: String
) {
    getLitterRobot4Activity(
        serial: $serial
        startTimestamp: $startTimestamp
        endTimestamp: $endTimestamp
        limit: $limit
        consumer: $consumer
    ) {
        serial
        measure
        timestamp
        value
        actionValue
        originalHex
        valueString
        stateString
        consumer
        commandSource
    }
}
```

**Variables:**

```json
{
    "serial": "<serial>",
    "limit": 100,
    "consumer": "app"
}
```

### Get Insights

```graphql
query GetLR4Insights(
    $serial: String!
    $startTimestamp: String
    $timezoneOffset: Int
) {
    getLitterRobot4Insights(
        serial: $serial
        startTimestamp: $startTimestamp
        timezoneOffset: $timezoneOffset
    ) {
        totalCycles
        averageCycles
        cycleHistory {
            date
            numberOfCycles
        }
        totalCatDetections
    }
}
```

**Variables:**

```json
{
    "serial": "<serial>",
    "startTimestamp": "2025-01-01T00:00:00.000000Z",
    "timezoneOffset": null
}
```

### Get Firmware Details

```graphql
query getFirmwareDetails($serial: String!) {
    litterRobot4CompareFirmwareVersion(serial: $serial) {
        isEspFirmwareUpdateNeeded
        isPicFirmwareUpdateNeeded
        isLaserboardFirmwareUpdateNeeded
        latestFirmware {
            espFirmwareVersion
            picFirmwareVersion
            laserBoardFirmwareVersion
        }
    }
}
```

**Variables:** `{ "serial": "<serial>" }`

---

## Mutations (Commands)

### Send Command

The primary way to control the robot:

```graphql
mutation sendCommand(
    $serial: String!
    $command: String!
    $value: String
    $commandSource: String
) {
    sendLitterRobot4Command(
        input: {
            serial: $serial
            command: $command
            value: $value
            commandSource: $commandSource
        }
    )
}
```

**Variables:**

```json
{
    "serial": "<serial>",
    "command": "<command_string>",
    "value": "<optional_json_string>"
}
```

### Rename Robot

```graphql
mutation rename($serial: String!, $name: String) {
    updateLitterRobot4(input: { serial: $serial, name: $name }) {
        name
    }
}
```

### Toggle Hopper

```graphql
mutation ToggleHopper($serial: String!, $isRemoved: Boolean!) {
    toggleHopper(serial: $serial, isRemoved: $isRemoved) {
        success
    }
}
```

### Trigger Firmware Update

```graphql
mutation updateFirmware($serial: String!) {
    litterRobot4TriggerFirmwareUpdate(input: { serial: $serial }) {
        isUpdateTriggered
        isEspFirmwareUpdateNeeded
        isPicFirmwareUpdateNeeded
        isLaserboardFirmwareUpdateNeeded
    }
}
```

---

## Subscriptions (Realtime WebSocket)

### WebSocket Connection

**URL:** `https://lr4.iothings.site/graphql/realtime`

**Query Parameters:**
- `header`: base64-encoded JSON `{"Authorization": "Bearer <id_token>", "host": "lr4.iothings.site"}`
- `payload`: base64-encoded JSON `{}`

**Headers:**
```
sec-websocket-protocol: graphql-ws
```

### Subscribe to Robot State

After WebSocket connection is established, send:

```json
{
    "id": "<unique_uuid>",
    "payload": {
        "data": "<json_string_of_query_below>",
        "extensions": {
            "authorization": {
                "Authorization": "Bearer <id_token>",
                "host": "lr4.iothings.site"
            }
        }
    },
    "type": "start"
}
```

Where the `data` field is a JSON string of:

```json
{
    "query": "subscription GetLR4($serial: String!) { litterRobot4StateSubscriptionBySerial(serial: $serial) { ...full model fields... } }",
    "variables": { "serial": "<serial>" }
}
```

### Unsubscribe

```json
{
    "id": "<same_uuid>",
    "type": "stop"
}
```

### WebSocket Message Types

| Type        | Meaning                           |
|-------------|-----------------------------------|
| `start_ack` | Subscription acknowledged         |
| `data`      | State update (parse `payload.data.litterRobot4StateSubscriptionBySerial`) |
| `ka`        | Keep-alive                        |
| `error`     | Error occurred                    |
| `complete`  | Subscription completed            |

### WebSocket Reconnection Strategy

Uses exponential backoff: `min(1 * 2^attempt + random(0,1), 300)` seconds.

On reconnection, all robots re-subscribe. Timeout for receiving messages is 300 seconds; on timeout, robots re-subscribe with a stop+start cycle.

---

## Command Strings

These are the `command` values passed to the `sendLitterRobot4Command` mutation:

| Command String           | Action                                |
|--------------------------|---------------------------------------|
| `cleanCycle`             | Start a clean cycle                   |
| `keyPadLockOutOff`       | Disable keypad lockout                |
| `keyPadLockOutOn`        | Enable keypad lockout                 |
| `nightLightModeAuto`     | Set night light to auto               |
| `nightLightModeOff`      | Turn night light off                  |
| `nightLightModeOn`       | Turn night light on                   |
| `panelBrightnessLow`     | Set panel brightness to low (25)      |
| `panelBrightnessMed`     | Set panel brightness to medium (50)   |
| `panelBrightnessHigh`    | Set panel brightness to high (100)    |
| `powerOff`               | Power off                             |
| `powerOn`                | Power on                              |
| `requestState`           | Request current state                 |
| `setClumpTime`           | Set clean cycle wait time             |
| `setNightLightValue`     | Set night light brightness value      |
| `shortResetPress`        | Reset (clears errors, may trigger cycle) |

### Commands with Values

**Set wait time** (`setClumpTime`):

```json
{ "value": "{\"clumpTime\": 7}" }
```

Valid wait times: `3, 7, 15, 25, 30` (minutes)

**Set night light brightness** (`setNightLightValue`):

```json
{ "value": "{\"nightLightPower\": 50}" }
```

Valid brightness levels: `25` (Low), `50` (Medium), `100` (High)

---

## Status Mapping

### Robot Status to Litter Box Status

| `robotStatus` field       | Mapped Status          | Code  |
|---------------------------|------------------------|-------|
| `ROBOT_BONNET`            | Bonnet Removed         | `BR`  |
| `ROBOT_CAT_DETECT`        | Cat Detected           | `CD`  |
| `ROBOT_CAT_DETECT_DELAY`  | Cat Sensor Timing      | `CST` |
| `ROBOT_CLEAN`             | Clean Cycle            | `CCP` |
| `ROBOT_EMPTY`             | Empty Cycle            | `EC`  |
| `ROBOT_FIND_DUMP`         | Clean Cycle            | `CCP` |
| `ROBOT_IDLE`              | Ready                  | `RDY` |
| `ROBOT_POWER_DOWN`        | Power Down             | `PWRD`|
| `ROBOT_POWER_OFF`         | Off                    | `OFF` |
| `ROBOT_POWER_UP`          | Power Up               | `PWRU`|

### Cycle State Overrides

| `robotCycleState` field       | Mapped Status              |
|-------------------------------|----------------------------|
| `CYCLE_STATE_CAT_DETECT`      | Cat Sensor Interrupted     |
| `CYCLE_STATE_PAUSE`           | Paused                     |

### Display Code Overrides

| `displayCode` field  | Mapped Status    |
|----------------------|------------------|
| `DC_CAT_DETECT`      | Cat Detected     |

### Full Status Resolution Order

1. If `isOnline` is `false` → **Offline**
2. Check `robotCycleState` against cycle state map
3. Check `robotStatus` against robot status map
4. If status is **Ready**:
   - Check `displayCode` against display code map
   - If `isDFIFull` is `true` → **Drawer Full**
5. Return mapped status (or **Unknown**)

---

## Enums and Constants

### LitterBoxStatus

| Code   | Text                                  | Min Cycles Left |
|--------|---------------------------------------|-----------------|
| `BR`   | Bonnet Removed                        | 3               |
| `CCC`  | Clean Cycle Complete                  | 3               |
| `CCP`  | Clean Cycle In Progress               | 3               |
| `CD`   | Cat Detected                          | 3               |
| `CSF`  | Cat Sensor Fault                      | 3               |
| `CSI`  | Cat Sensor Interrupted                | 3               |
| `CST`  | Cat Sensor Timing                     | 3               |
| `DF1`  | Drawer Almost Full - 2 Cycles Left    | 2               |
| `DF2`  | Drawer Almost Full - 1 Cycle Left     | 1               |
| `DFS`  | Drawer Full                           | 0               |
| `DHF`  | Dump + Home Position Fault            | 3               |
| `DPF`  | Dump Position Fault                   | 3               |
| `EC`   | Empty Cycle                           | 3               |
| `HPF`  | Home Position Fault                   | 3               |
| `OFF`  | Off                                   | 3               |
| `OFFLINE` | Offline                            | 3               |
| `OTF`  | Over Torque Fault                     | 3               |
| `P`    | Clean Cycle Paused                    | 3               |
| `PD`   | Pinch Detect                          | 3               |
| `PWRD` | Powering Down                         | 3               |
| `PWRU` | Powering Up                           | 3               |
| `RDY`  | Ready                                 | 3               |
| `SCF`  | Cat Sensor Fault At Startup           | 3               |
| `SDF`  | Drawer Full At Startup                | 0               |
| `SPF`  | Pinch Detect At Startup               | 3               |

### BrightnessLevel

| Name   | Value |
|--------|-------|
| LOW    | 25    |
| MEDIUM | 50    |
| HIGH   | 100   |

### NightLightMode

`OFF`, `ON`, `AUTO`

### FirmwareUpdateStatus

`NONE`, `TRIGGERED`, `PICTRIGGERED`, `LASERBOARDTRIGGERED`, `ESPTRIGGERED`, `STARTED`, `IN_PROGRESS`, `SUCCEEDED`, `FAILED`, `CANCELED`, `DELETED`, `REJECTED`, `TIMED_OUT`, `REMOVED`, `COMPLETED`, `CANCELLATION_IN_PROGRESS`, `DELETION_IN_PROGRESS`

### HopperStatus

`ENABLED`, `DISABLED`, `MOTOR_FAULT_SHORT`, `MOTOR_OT_AMPS`, `MOTOR_DISCONNECTED`, `EMPTY`

### LitterLevelState

`OVERFILL`, `OPTIMAL`, `REFILL`, `LOW`, `EMPTY`

### SurfaceType

`TILE`, `CARPET`, `UNKNOWN`

### UsbFaultStatus

`NONE`, `CLEAR`, `SET`

### WifiModeStatus

`NONE`, `OFF`, `OFF_WAITING`, `OFF_CONNECTED`, `OFF_FAULT`, `HOTSPOT_WAITING`, `HOTSPOT_CONNECTED`, `HOTSPOT_FAULT`, `ROUTER_WAITING`, `ROUTER_CONNECTED`, `ROUTER_FAULT`

---

## Data Properties

Summary of all readable properties exposed by the `LitterRobot4` class:

| Property                          | Type               | Source Field(s)                     | Description                                                |
|-----------------------------------|--------------------|-------------------------------------|------------------------------------------------------------|
| `id`                              | `str`              | `unitId`                            | Unique unit identifier                                     |
| `name`                            | `str`              | `name`                              | User-assigned robot name                                   |
| `serial`                          | `str`              | `serial`                            | Serial number                                              |
| `model`                           | `str`              | (hardcoded)                         | Always `"Litter-Robot 4"`                                  |
| `is_online`                       | `bool`             | `isOnline`                          | Whether the robot is connected                             |
| `status`                          | `LitterBoxStatus`  | multiple fields                     | Resolved status (see Status Resolution Order above)        |
| `status_code`                     | `str`              | derived                             | Status enum value or raw `robotStatus`                     |
| `firmware`                        | `str`              | `espFirmware`, `picFirmwareVersion`, `laserBoardFirmwareVersion` | Formatted firmware string       |
| `firmware_update_status`          | `str`              | `firmwareUpdateStatus`              | Current firmware update state                              |
| `firmware_update_triggered`       | `bool`             | `isFirmwareUpdateTriggered`         | Whether a firmware update is in progress                   |
| `clean_cycle_wait_time_minutes`   | `int`              | `cleanCycleWaitTime`                | Minutes to wait before auto-clean (default: 7)             |
| `cycle_capacity`                  | `int`              | `DFINumberOfCycles`                 | Anticipated cycles before drawer full                      |
| `cycle_count`                     | `int`              | `odometerCleanCycles`               | Cycles since last drawer reset                             |
| `cycles_after_drawer_full`        | `int`              | `DFIFullCounter`                    | Cycles performed after drawer full indication              |
| `is_drawer_full_indicator_triggered` | `bool`          | `isDFIFull`                         | Drawer full indicator active                               |
| `is_waste_drawer_full`            | `bool`             | `isDFIFull`                         | Same as above                                              |
| `waste_drawer_level`              | `float`            | `DFILevelPercent`                   | Approximate waste drawer fill percentage                   |
| `litter_level`                    | `float`            | `litterLevelPercentage`             | Litter level percentage (0-100)                            |
| `litter_level_state`              | `LitterLevelState` | `litterLevelState`                  | OVERFILL / OPTIMAL / REFILL / LOW / EMPTY                  |
| `night_light_mode`                | `NightLightMode`   | `nightLightMode`                    | OFF / ON / AUTO                                            |
| `night_light_mode_enabled`        | `bool`             | `nightLightMode`                    | `True` if not OFF                                          |
| `night_light_brightness`          | `int`              | `nightLightBrightness`              | Brightness value (25/50/100)                               |
| `panel_brightness`                | `BrightnessLevel`  | `panelBrightnessHigh`               | Panel brightness level                                     |
| `panel_lock_enabled`              | `bool`             | `isKeypadLockout`                   | Whether keypad is locked                                   |
| `is_sleeping`                     | `bool`             | `sleepStatus`                       | `True` if `sleepStatus != "WAKE"`                          |
| `sleep_mode_enabled`              | `bool`             | `weekdaySleepModeEnabled`           | `True` if any day has sleep enabled                        |
| `sleep_mode_start_time`           | `datetime`         | `weekdaySleepModeEnabled`           | Computed next sleep start                                  |
| `sleep_mode_end_time`             | `datetime`         | `weekdaySleepModeEnabled`           | Computed next sleep end                                    |
| `pet_weight`                      | `float`            | `catWeight`                         | Last recorded pet weight in lbs                            |
| `scoops_saved_count`              | `int`              | `scoopsSavedCount`                  | Cumulative scoops saved                                    |
| `power_status`                    | `str`              | `unitPowerType`                     | `AC` (mains), `DC` (battery), `NC` (unknown)              |
| `hopper_status`                   | `HopperStatus`     | `hopperStatus`                      | Litter hopper state                                        |
| `is_hopper_removed`               | `bool`             | `isHopperRemoved`                   | Whether hopper is removed/disabled                         |
| `surface_type`                    | `SurfaceType`      | `surfaceType`                       | TILE / CARPET / UNKNOWN                                    |
| `usb_fault_status`                | `UsbFaultStatus`   | `USBFaultStatus`                    | USB fault state                                            |
| `wifi_mode_status`                | `WifiModeStatus`   | `wifiModeStatus`                    | Wi-Fi connection state                                     |
| `setup_date`                      | `datetime`         | `setupDateTime`                     | When the robot was onboarded                               |
| `last_seen`                       | `datetime`         | `lastSeen`                          | Last time robot reported in                                |
| `is_onboarded`                    | `bool`             | `isOnboarded`                       | Whether setup is complete                                  |

---

## Activity History

Activity entries have these fields:

```
serial, measure, timestamp, value, actionValue, originalHex, valueString, stateString, consumer, commandSource
```

### Activity Value Mapping

| `value` field                 | Display Text                 | Notes                                  |
|-------------------------------|------------------------------|----------------------------------------|
| `bonnetRemovedYes`            | Bonnet Removed               |                                        |
| `catDetectStuckLaser`         | Cat Sensor Fault             |                                        |
| `catWeight`                   | Pet Weight Recorded          | Append `: <actionValue> lbs`           |
| `DFIFullFlagOn`               | Drawer Full                  |                                        |
| `litterHopperDispensed`       | Litter Dispensed             | Append `: <actionValue>`               |
| `odometerCleanCycles`         | Clean Cycles                 | Append `: <actionValue>`               |
| `powerTypeDC`                 | Battery Backup               |                                        |
| `robotCycleStateCatDetect`    | Cat Sensor Interrupted       |                                        |
| `robotCycleStatusDump`        | Clean Cycle                  |                                        |
| `robotCycleStatusIdle`        | Clean Cycle Complete         |                                        |
| `robotStatusCatDetect`        | Cat Detected                 |                                        |

---

## Insights

Response structure:

```json
{
    "totalCycles": 150,
    "averageCycles": 5.0,
    "cycleHistory": [
        { "date": "2025-01-15", "numberOfCycles": 4 },
        { "date": "2025-01-16", "numberOfCycles": 6 }
    ],
    "totalCatDetections": 200
}
```

---

## Usage Example

Minimal usage pattern with `pylitterbot`:

```python
import asyncio
from pylitterbot import Account

async def main():
    account = Account()
    try:
        await account.connect(
            username="your_email",
            password="your_password",
            load_robots=True
        )

        for robot in account.robots:
            print(f"Name: {robot.name}, Serial: {robot.serial}")
            print(f"Status: {robot.status}")
            print(f"Litter Level: {robot.litter_level}%")
            print(f"Waste Drawer: {robot.waste_drawer_level}%")

            # Start a clean cycle
            await robot.start_cleaning()

            # Get activity history
            activities = await robot.get_activity_history(limit=10)
            for activity in activities:
                print(activity)

            # Get insights for last 30 days
            insight = await robot.get_insight(days=30)
            print(insight)
    finally:
        await account.disconnect()

asyncio.run(main())
```

---

## MCP Server Tool Suggestions

Based on the API capabilities, here are recommended MCP tools to expose:

| Tool Name                  | Description                                    | Parameters                          |
|----------------------------|------------------------------------------------|-------------------------------------|
| `get_robots`               | List all LR4 robots on the account             | none                                |
| `get_robot_status`         | Get current status of a specific robot         | `serial`                            |
| `start_clean_cycle`        | Trigger a clean cycle                          | `serial`                            |
| `reset_robot`              | Reset the robot (clear errors)                 | `serial`                            |
| `set_power`                | Turn robot on/off                              | `serial`, `on: bool`                |
| `set_night_light`          | Turn night light on/off                        | `serial`, `on: bool`                |
| `set_night_light_mode`     | Set night light mode                           | `serial`, `mode: OFF/ON/AUTO`       |
| `set_night_light_brightness` | Set night light brightness                   | `serial`, `brightness: 25/50/100`   |
| `set_panel_brightness`     | Set panel brightness                           | `serial`, `brightness: 25/50/100`   |
| `set_panel_lock`           | Enable/disable keypad lockout                  | `serial`, `locked: bool`            |
| `set_wait_time`            | Set clean cycle wait time                      | `serial`, `minutes: 3/7/15/25/30`   |
| `set_name`                 | Rename the robot                               | `serial`, `name: str`               |
| `toggle_hopper`            | Enable/disable litter hopper                   | `serial`, `removed: bool`           |
| `get_activity_history`     | Get recent activity log                        | `serial`, `limit: int`              |
| `get_insights`             | Get usage insights over a period               | `serial`, `days: int`               |
| `get_firmware_details`     | Check firmware version and updates             | `serial`                            |
| `update_firmware`          | Trigger a firmware update                      | `serial`                            |

---

## Dependencies

The original library uses:

| Package      | Purpose                              |
|--------------|--------------------------------------|
| `aiohttp`    | Async HTTP client + WebSocket        |
| `pycognito`  | AWS Cognito authentication           |
| `pyjwt`      | JWT token decoding and validation    |
| `deepdiff`   | Detecting data changes               |

---

## Sensitive Fields (Redacted in Logs)

The library redacts these fields when logging:

```
token, access_token, id_token, idToken, refresh_token, refreshToken,
userId, userEmail, sessionId, oneSignalPlayerId, deviceId, id,
litterRobotId, unitId, litterRobotSerial, serial, s3ImageURL
```
