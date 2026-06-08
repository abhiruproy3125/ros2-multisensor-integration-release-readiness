# Sensor Interface Control Document

## Purpose

This document defines the fallback CSV interfaces for the multi-sensor integration extension. The same logical fields can later be mapped to ROS2 messages or topics.

## Radar Input: `radar_data.csv`

| Field | Type | Rule |
| --- | --- | --- |
| `timestamp` | ISO-8601 string | Required |
| `radar_object_id` | string | Required, unique per generated object |
| `range_m` | float | 0.0 to 250.0 |
| `relative_velocity_mps` | float | -80.0 to 80.0 |
| `azimuth_deg` | float | -180.0 to 180.0 |
| `radar_confidence` | float | 0.0 to 1.0 |
| `error_flag` | boolean-like string | `true` or `false` |

## Camera Input: `camera_data.csv`

| Field | Type | Rule |
| --- | --- | --- |
| `timestamp` | ISO-8601 string | Required |
| `camera_object_id` | string | Required, unique per generated object |
| `object_class` | string | `vehicle`, `pedestrian`, or `cyclist` |
| `bbox_x` | integer | 0 or greater |
| `bbox_y` | integer | 0 or greater |
| `bbox_width` | integer | Greater than 0 |
| `bbox_height` | integer | Greater than 0 |
| `camera_confidence` | float | 0.0 to 1.0 |
| `error_flag` | boolean-like string | `true` or `false` |

## IMU Input: `imu_data.csv`

| Field | Type | Rule |
| --- | --- | --- |
| `timestamp` | ISO-8601 string | Required |
| `acceleration_x` | float | metres per second squared |
| `acceleration_y` | float | metres per second squared |
| `acceleration_z` | float | metres per second squared |
| `gyro_x` | float | radians per second |
| `gyro_y` | float | radians per second |
| `gyro_z` | float | radians per second |
| `imu_status` | string | `stable`, `accelerating`, `turning`, or `unstable` |
| `error_flag` | boolean-like string | `true` or `false` |

## Fused Output: `fused_sensor_stream.csv`

| Field | Type | Rule |
| --- | --- | --- |
| `timestamp` | ISO-8601 string | Radar timestamp used as fusion reference |
| `fused_object_id` | string | Unique fused object identifier |
| `source_radar_id` | string | Matched radar object ID |
| `source_camera_id` | string | Matched camera object ID |
| `object_class` | string | Camera-derived class |
| `estimated_distance_m` | float | Radar-derived distance |
| `estimated_relative_velocity_mps` | float | Radar-derived relative velocity |
| `azimuth_deg` | float | Radar-derived azimuth |
| `fusion_confidence` | float | Weighted confidence score from 0.0 to 1.0 |
| `imu_motion_state` | string | IMU-derived motion state |
| `fusion_status` | string | `Fused`, `Warning`, or `Rejected` |
| `anomaly_detected` | boolean-like string | `true` if fusion quality rules fail |
| `sync_delta_ms` | float | Maximum timestamp difference across matched sensor inputs |

