/**
 * MTR standard telemetry model (master prompt §6.4).
 *
 * Every device adapter translates its manufacturer payload into this shape.
 * Fields the device did not supply stay `null` — they are never estimated or fabricated.
 */
export interface StandardTelemetry {
  device_id: string;              // MTR internal ID when known, otherwise `${manufacturer}:${identifier}`
  device_identifier: string;      // IMEI or manufacturer serial
  manufacturer: string;
  animal_id: string | null;       // resolved later from device_assignments
  timestamp: string;              // GPS/event time from the device (ISO 8601, UTC)
  received_at: string;            // server receipt time (ISO 8601, UTC)
  latitude: number | null;
  longitude: number | null;
  altitude_m: number | null;
  gps_accuracy: number | null;    // metres; only when the device reports a true accuracy figure
  satellites: number | null;
  speed: number | null;           // km/h
  heading: number | null;         // degrees
  battery_percentage: number | null;
  battery_voltage_mv: number | null;
  gsm_signal: number | null;      // 0–100 (scaled from the device's own scale; see adapter)
  firmware_version: string | null;
  source: "device" | "simulated";
  is_historical_upload: boolean;  // true when the record arrived late (store-and-forward)
  raw: Record<string, number | string>; // unmapped manufacturer fields, kept for diagnostics
}

export type LocationState = "LIVE" | "DELAYED" | "STALE" | "UNKNOWN";

export interface FreshnessConfig {
  /** A record is LIVE if its GPS time is within this many minutes of now. */
  liveThresholdMin: number;
  /** A record that arrived more than this many minutes after its GPS time is a delayed upload. */
  delayedUploadMin: number;
}

export const DEFAULT_FRESHNESS: FreshnessConfig = { liveThresholdMin: 15, delayedUploadMin: 5 };

/** Did this record reach the server late enough to count as store-and-forward data? */
export function isHistoricalUpload(gpsTime: Date, receivedAt: Date, cfg: FreshnessConfig = DEFAULT_FRESHNESS): boolean {
  return receivedAt.getTime() - gpsTime.getTime() > cfg.delayedUploadMin * 60_000;
}

/**
 * Classify an animal's current location state from its latest record (master prompt §5.3).
 * A registered device is never assumed live: no record → UNKNOWN.
 */
export function classifyLocation(
  latest: Pick<StandardTelemetry, "timestamp" | "received_at" | "latitude" | "longitude" | "is_historical_upload"> | null,
  lastCommunication: Date | null,
  now: Date,
  cfg: FreshnessConfig = DEFAULT_FRESHNESS,
): LocationState {
  if (!latest || latest.latitude == null || latest.longitude == null) return "UNKNOWN";
  const gpsAgeMin = (now.getTime() - new Date(latest.timestamp).getTime()) / 60_000;
  const commAgeMin = lastCommunication ? (now.getTime() - lastCommunication.getTime()) / 60_000 : Infinity;
  if (gpsAgeMin <= cfg.liveThresholdMin && !latest.is_historical_upload) return "LIVE";
  if (latest.is_historical_upload && commAgeMin <= cfg.liveThresholdMin) return "DELAYED";
  return "STALE";
}
