# Data Synchronisation Strategy

## Purpose

This document explains how the fallback pipeline synchronises simulated radar, camera, and IMU streams.

## Timestamp Matching

Radar is the reference stream. For each radar detection, the fusion step finds:

- the nearest camera detection by timestamp;
- the nearest IMU message by timestamp.

The maximum difference between radar-camera and radar-IMU timestamps is recorded as `sync_delta_ms`.

## Thresholds

| Threshold | Value | Release Impact |
| --- | --- | --- |
| Synchronisation window | 100 ms | Above this value, the fused object is rejected |
| Warning region | 75 ms to 100 ms | The fused object is marked as a warning |
| Release synchronisation quality | 95 percent | Below this value, release readiness is blocked |

## Synchronisation Warnings

Synchronisation warnings indicate that the system is still producing fused output, but the evidence should be reviewed before release. Excessive synchronisation warnings reduce the dashboard synchronisation-quality score.

## Release Impact

The release gate is blocked if synchronisation quality falls below the configured threshold. This keeps timing quality visible as a release decision input rather than treating it as an implementation detail.

