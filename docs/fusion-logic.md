# Fusion Logic

## Purpose

The fusion logic is intentionally lightweight and explainable. It is not a production autonomous-driving perception algorithm. It exists to demonstrate integration behaviour, interface control, synchronisation checks, confidence scoring, anomaly detection, and release-readiness governance.

## Inputs

- Radar provides object distance, relative velocity, azimuth, and radar confidence.
- Camera provides object class, bounding-box metadata, and camera confidence.
- IMU provides motion state context.

## Matching Rule

Radar detections are used as the reference stream. For each radar detection, the fallback pipeline selects:

- the camera detection with the nearest timestamp;
- the IMU message with the nearest timestamp.

The match is considered synchronised when the maximum timestamp delta is within the configured synchronisation window.

## Field Ownership

| Fused Field | Source |
| --- | --- |
| Distance | Radar |
| Relative velocity | Radar |
| Azimuth | Radar |
| Object class | Camera |
| Motion state | IMU |
| Fusion confidence | Weighted calculation |

## Confidence Formula

```text
fusion_confidence =
    radar_confidence * 0.45 +
    camera_confidence * 0.45 +
    imu_status_contribution * 0.10
```

IMU contribution:

| IMU State | Contribution |
| --- | --- |
| stable | 1.00 |
| accelerating | 0.85 |
| turning | 0.75 |
| unstable | 0.25 |

## Anomaly Rules

`anomaly_detected` is `true` when any of the following are true:

- radar confidence is below threshold;
- camera confidence is below threshold;
- timestamp difference exceeds synchronisation threshold;
- IMU status is `unstable`;
- any source sensor `error_flag` is `true`.

## Assumptions and Limitations

- No real sensor physics are modelled.
- Object association is timestamp-based only.
- Camera and radar IDs are not spatially associated.
- The design favours traceability and interview clarity over perception sophistication.
- LiDAR is reserved as a future extension so the first multi-sensor version remains achievable.

