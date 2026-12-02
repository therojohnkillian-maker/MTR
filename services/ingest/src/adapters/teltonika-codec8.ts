/**
 * Teltonika Codec 8 adapter (TCP).
 *
 * Protocol reference: https://wiki.teltonika-gps.com/view/Codec  (Codec 8, TCP)
 *   1. Device opens a TCP connection and sends its IMEI: 2-byte length + ASCII digits.
 *   2. Server replies 0x01 (accept) or 0x00 (reject).
 *   3. Device sends AVL packets: 4-byte zero preamble, 4-byte data length, codec ID 0x08,
 *      record count, records, record count again, 4-byte CRC-16/IBM of the data field.
 *   4. Server replies with the number of accepted records as a 4-byte big-endian integer.
 *      Records the server does not acknowledge stay in device flash and are re-sent,
 *      which is what makes store-and-forward work.
 *
 * Applies to Teltonika TAT1xx and FMx devices that use Codec 8 over TCP. Verified only
 * against Teltonika's published example packets — NOT yet against real hardware (Phase 3).
 */
import { type StandardTelemetry, type FreshnessConfig, DEFAULT_FRESHNESS, isHistoricalUpload } from "../telemetry.ts";

export interface AvlRecord {
  timestamp: Date;
  priority: number;
  longitude: number;   // degrees
  latitude: number;    // degrees
  altitude: number;    // metres
  angle: number;       // degrees
  satellites: number;
  speed: number;       // km/h
  eventIoId: number;
  io: Map<number, bigint>;
}

export interface AvlPacket {
  codecId: number;
  records: AvlRecord[];
  crcOk: boolean;
}

export class Codec8Error extends Error {}

/** CRC-16/IBM (poly 0xA001, reflected, init 0) as specified by Teltonika. */
export function crc16ibm(buf: Uint8Array): number {
  let crc = 0;
  for (const byte of buf) {
    crc ^= byte;
    for (let i = 0; i < 8; i++) crc = crc & 1 ? (crc >>> 1) ^ 0xa001 : crc >>> 1;
  }
  return crc & 0xffff;
}

/** Parse the IMEI handshake frame. Returns null if the buffer is incomplete. */
export function parseImei(buf: Buffer): { imei: string; bytesUsed: number } | null {
  if (buf.length < 2) return null;
  const len = buf.readUInt16BE(0);
  if (len < 1 || len > 20) throw new Codec8Error(`Implausible IMEI length ${len}`);
  if (buf.length < 2 + len) return null;
  const imei = buf.subarray(2, 2 + len).toString("ascii");
  if (!/^\d{15,17}$/.test(imei)) throw new Codec8Error("IMEI must be 15–17 digits");
  return { imei, bytesUsed: 2 + len };
}

/** How many bytes the next complete AVL frame needs, or null if the header is incomplete. */
export function frameLength(buf: Buffer): number | null {
  if (buf.length < 8) return null;
  if (buf.readUInt32BE(0) !== 0) throw new Codec8Error("Missing zero preamble");
  return 8 + buf.readUInt32BE(4) + 4;
}

/** Decode one complete Codec 8 TCP frame. */
export function parseAvlPacket(frame: Buffer): AvlPacket {
  const need = frameLength(frame);
  if (need == null || frame.length < need) throw new Codec8Error("Incomplete frame");
  const dataLen = frame.readUInt32BE(4);
  const data = frame.subarray(8, 8 + dataLen);
  const crc = frame.readUInt32BE(8 + dataLen);
  const crcOk = crc16ibm(data) === crc;

  let p = 0;
  const codecId = data[p++];
  if (codecId !== 0x08) throw new Codec8Error(`Unsupported codec 0x${codecId.toString(16)} (adapter handles Codec 8 only)`);
  const n1 = data[p++];
  const records: AvlRecord[] = [];
  for (let r = 0; r < n1; r++) {
    const timestamp = new Date(Number(data.readBigUInt64BE(p))); p += 8;
    const priority = data[p++];
    const longitude = data.readInt32BE(p) / 1e7; p += 4;
    const latitude = data.readInt32BE(p) / 1e7; p += 4;
    const altitude = data.readInt16BE(p); p += 2;
    const angle = data.readUInt16BE(p); p += 2;
    const satellites = data[p++];
    const speed = data.readUInt16BE(p); p += 2;
    const eventIoId = data[p++];
    p++; // total IO count (redundant)
    const io = new Map<number, bigint>();
    for (const size of [1, 2, 4, 8]) {
      const count = data[p++];
      for (let i = 0; i < count; i++) {
        const id = data[p++];
        const v = size === 1 ? BigInt(data[p]) : size === 2 ? BigInt(data.readUInt16BE(p)) : size === 4 ? BigInt(data.readUInt32BE(p)) : data.readBigUInt64BE(p);
        p += size;
        io.set(id, v);
      }
    }
    records.push({ timestamp, priority, longitude, latitude, altitude, angle, satellites, speed, eventIoId, io });
  }
  const n2 = data[p++];
  if (n2 !== n1) throw new Codec8Error(`Record count mismatch (${n1} vs ${n2})`);
  if (p !== data.length) throw new Codec8Error("Trailing bytes in data field");
  return { codecId, records, crcOk };
}

/** Server acknowledgement: number of accepted records, 4-byte big-endian. */
export function ackFor(count: number): Buffer {
  const b = Buffer.alloc(4);
  b.writeUInt32BE(count);
  return b;
}

/**
 * Teltonika AVL IO IDs mapped into standard fields. Only these are interpreted;
 * everything else is kept in `raw` by ID. Sources: Teltonika "FMB AVL ID" / TAT1xx IO lists.
 *   21  GSM signal level, 0–5          → gsm_signal = level × 20 (0–100 scale)
 *   67  Battery voltage, mV            → battery_voltage_mv
 *   113 Battery level, %               → battery_percentage
 */
const IO_GSM = 21, IO_BATT_MV = 67, IO_BATT_PCT = 113;

export function toStandardTelemetry(
  rec: AvlRecord,
  imei: string,
  receivedAt: Date,
  opts: { source?: "device" | "simulated"; freshness?: FreshnessConfig } = {},
): StandardTelemetry {
  const has = (id: number) => rec.io.has(id);
  const num = (id: number) => Number(rec.io.get(id));
  // Teltonika reports 0/0 coordinates and 0 satellites when there is no valid GNSS fix.
  const validFix = rec.satellites > 0 && !(rec.latitude === 0 && rec.longitude === 0);
  const raw: Record<string, number | string> = { priority: rec.priority, event_io_id: rec.eventIoId };
  for (const [id, v] of rec.io) if (![IO_GSM, IO_BATT_MV, IO_BATT_PCT].includes(id)) raw[`io_${id}`] = v.toString();
  return {
    device_id: `teltonika:${imei}`,
    device_identifier: imei,
    manufacturer: "Teltonika",
    animal_id: null,
    timestamp: rec.timestamp.toISOString(),
    received_at: receivedAt.toISOString(),
    latitude: validFix ? rec.latitude : null,
    longitude: validFix ? rec.longitude : null,
    altitude_m: validFix ? rec.altitude : null,
    gps_accuracy: null, // Codec 8 carries no accuracy in metres; HDOP/PDOP, if sent, stay in raw
    satellites: rec.satellites,
    speed: validFix ? rec.speed : null,
    heading: validFix ? rec.angle : null,
    battery_percentage: has(IO_BATT_PCT) ? num(IO_BATT_PCT) : null,
    battery_voltage_mv: has(IO_BATT_MV) ? num(IO_BATT_MV) : null,
    gsm_signal: has(IO_GSM) ? Math.min(5, num(IO_GSM)) * 20 : null,
    firmware_version: null,
    source: opts.source ?? "device",
    is_historical_upload: isHistoricalUpload(rec.timestamp, receivedAt, opts.freshness ?? DEFAULT_FRESHNESS),
    raw,
  };
}

/* ---------- Encoder (used by the device simulator and tests; never by production ingest) ---------- */

export interface EncodeRecord {
  timestamp: Date; latitude: number; longitude: number; altitude?: number; angle?: number;
  satellites?: number; speed?: number; priority?: number; eventIoId?: number;
  io?: { id: number; size: 1 | 2 | 4 | 8; value: number | bigint }[];
}

export function encodeImei(imei: string): Buffer {
  const b = Buffer.alloc(2 + imei.length);
  b.writeUInt16BE(imei.length);
  b.write(imei, 2, "ascii");
  return b;
}

export function encodeAvlPacket(records: EncodeRecord[]): Buffer {
  const parts: Buffer[] = [Buffer.from([0x08, records.length])];
  for (const r of records) {
    const h = Buffer.alloc(26);
    h.writeBigUInt64BE(BigInt(r.timestamp.getTime()), 0);
    h[8] = r.priority ?? 0;
    h.writeInt32BE(Math.round(r.longitude * 1e7), 9);
    h.writeInt32BE(Math.round(r.latitude * 1e7), 13);
    h.writeInt16BE(r.altitude ?? 0, 17);
    h.writeUInt16BE(r.angle ?? 0, 19);
    h[21] = r.satellites ?? 8;
    h.writeUInt16BE(r.speed ?? 0, 22);
    h[24] = r.eventIoId ?? 0;
    const io = r.io ?? [];
    h[25] = io.length;
    parts.push(h);
    for (const size of [1, 2, 4, 8] as const) {
      const group = io.filter((e) => e.size === size);
      parts.push(Buffer.from([group.length]));
      for (const e of group) {
        const b = Buffer.alloc(1 + size);
        b[0] = e.id;
        if (size === 1) b[1] = Number(e.value);
        else if (size === 2) b.writeUInt16BE(Number(e.value), 1);
        else if (size === 4) b.writeUInt32BE(Number(e.value), 1);
        else b.writeBigUInt64BE(BigInt(e.value), 1);
        parts.push(b);
      }
    }
  }
  parts.push(Buffer.from([records.length]));
  const data = Buffer.concat(parts);
  const head = Buffer.alloc(8);
  head.writeUInt32BE(data.length, 4);
  const tail = Buffer.alloc(4);
  tail.writeUInt32BE(crc16ibm(data));
  return Buffer.concat([head, data, tail]);
}
