# Interface Control Document

## Interface Baseline

| Item | Value |
| --- | --- |
| Interface name | Simulated Sensor Message |
| Schema version | sensor_msg_v1 |
| Initial implementation | CSV fallback |
| Future implementation | ROS2 topic/message |
| Owning component | `simulated_sensor_node` |
| Consuming component | `processing_node` |

## `sensor_msg_v1` Fields

| Field | Type | Required | Range or Rule | Notes |
| --- | --- | --- | --- | --- |
| `timestamp` | ISO-8601 string | Yes | Must parse as a timestamp | Message production time |
| `sensor_id` | string | Yes | Non-empty | Example: `sensor_alpha` |
| `position_x` | float | Yes | -1000.0 to 1000.0 | Simulated position |
| `position_y` | float | Yes | -1000.0 to 1000.0 | Simulated position |
| `velocity` | float | Yes | 0.0 to 50.0 | Simulated speed |
| `signal_quality` | float | Yes | 0.0 to 1.0 | Signal confidence |
| `error_flag` | boolean-like string | Yes | `true` or `false` | Error condition from source |

## Processed Output Interface

| Field | Type | Required | Rule |
| --- | --- | --- | --- |
| `timestamp` | ISO-8601 string | Yes | Copied from source message |
| `sensor_id` | string | Yes | Copied from source message |
| `valid_message` | boolean-like string | Yes | `true` if validation passed |
| `latency_ms` | float | Yes | Gap from previous message for the same sensor |
| `derived_status` | string | Yes | Green, Amber, or Red |
| `anomaly_detected` | boolean-like string | Yes | `true` if validation or latency issue found |

## Interface Control Rules

- Schema changes require this document to be updated.
- Required fields must not be removed within a release candidate.
- Units and validation ranges must remain stable within `RC-001`.
- Processing scripts and tests must fail clearly when mandatory fields are missing.
- ROS2 message definitions should preserve the same logical fields as the fallback schema.

