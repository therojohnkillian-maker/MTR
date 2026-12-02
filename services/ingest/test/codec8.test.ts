import { test } from "node:test";
import assert from "node:assert/strict";
import net from "node:net";
import { once } from "node:events";
import {
  crc16ibm, parseImei, parseAvlPacket, toStandardTelemetry, encodeAvlPacket, encodeImei, ackFor,
} from "../src/adapters/teltonika-codec8.ts";
import { classifyLocation } from "../src/telemetry.ts";
import { createIngestServer, dedupeKey, type DeviceRegistry } from "../src/server.ts";
import type { StandardTelemetry } from "../src/telemetry.ts";

// Teltonika's published Codec 8 examples (wiki.teltonika-gps.com/view/Codec)
const EXAMPLE_1 = "000000000000003608010000016B40D8EA30010000000000000000000000000000000105021503010101425E0F01F10000601A014E0000000000000000010000C7CF";
const EXAMPLE_2 = "000000000000002808010000016B40D9AD80010000000000000000000000000000000103021503010101425E100000010000F22A";

test("decodes Teltonika example 1 exactly as documented", () => {
  const pkt = parseAvlPacket(Buffer.from(EXAMPLE_1, "hex"));
  assert.equal(pkt.crcOk, true);
  assert.equal(pkt.records.length, 1);
  const r = pkt.records[0];
  assert.equal(r.timestamp.toISOString(), "2019-06-10T10:04:46.000Z");
  assert.equal(r.priority, 1);
  assert.equal(r.eventIoId, 1);
  assert.equal(r.io.get(21), 3n);          // GSM signal
  assert.equal(r.io.get(1), 1n);           // DIN1
  assert.equal(r.io.get(66), 0x5e0fn);     // external voltage
  assert.equal(r.io.get(241), 0x601an);    // active GSM operator
  assert.equal(r.io.get(78), 0n);          // iButton
});

test("decodes Teltonika example 2 and validates CRC", () => {
  const pkt = parseAvlPacket(Buffer.from(EXAMPLE_2, "hex"));
  assert.equal(pkt.crcOk, true);
  assert.equal(pkt.records[0].io.get(66), 0x5e10n);
});

test("detects a corrupted packet via CRC", () => {
  const bad = Buffer.from(EXAMPLE_2, "hex");
  bad[20] ^= 0xff;
  assert.equal(parseAvlPacket(bad).crcOk, false);
});

test("parses the documented IMEI handshake", () => {
  const h = parseImei(Buffer.from("000F333536333037303432343431303133", "hex"));
  assert.deepEqual(h, { imei: "356307042441013", bytesUsed: 17 });
});

test("no GNSS fix → location fields stay null (nothing fabricated)", () => {
  const rec = parseAvlPacket(Buffer.from(EXAMPLE_1, "hex")).records[0];
  const t = toStandardTelemetry(rec, "356307042441013", new Date("2019-06-10T10:05:00Z"));
  assert.equal(t.latitude, null);
  assert.equal(t.longitude, null);
  assert.equal(t.battery_percentage, null); // IO 113 not present
  assert.equal(t.gps_accuracy, null);
  assert.equal(t.gsm_signal, 60);           // level 3 of 5
  assert.equal(classifyLocation(t, new Date(t.received_at), new Date(t.received_at)), "UNKNOWN");
});

test("encoder round-trips a Botswana position with battery data", () => {
  const ts = new Date("2026-12-02T10:30:00Z");
  const buf = encodeAvlPacket([{ timestamp: ts, latitude: -24.6544, longitude: 25.9010, satellites: 9, speed: 2,
    io: [{ id: 21, size: 1, value: 4 }, { id: 113, size: 1, value: 85 }, { id: 67, size: 2, value: 7120 }] }]);
  const pkt = parseAvlPacket(buf);
  assert.equal(pkt.crcOk, true);
  const t = toStandardTelemetry(pkt.records[0], "350000000000001", new Date("2026-12-02T10:30:20Z"));
  assert.equal(t.latitude, -24.6544);
  assert.equal(t.longitude, 25.901);
  assert.equal(t.battery_percentage, 85);
  assert.equal(t.battery_voltage_mv, 7120);
  assert.equal(t.is_historical_upload, false);
});

test("location states: LIVE, DELAYED, STALE", () => {
  const now = new Date("2026-12-02T12:00:00Z");
  const mk = (gps: string, recv: string, hist: boolean) => ({ timestamp: gps, received_at: recv, latitude: -24.6, longitude: 25.9, is_historical_upload: hist });
  assert.equal(classifyLocation(mk("2026-12-02T11:55:00Z", "2026-12-02T11:55:10Z", false), new Date("2026-12-02T11:55:10Z"), now), "LIVE");
  assert.equal(classifyLocation(mk("2026-12-02T09:00:00Z", "2026-12-02T11:58:00Z", true), new Date("2026-12-02T11:58:00Z"), now), "DELAYED");
  assert.equal(classifyLocation(mk("2026-12-01T17:00:00Z", "2026-12-01T17:00:05Z", false), new Date("2026-12-01T17:00:05Z"), now), "STALE");
});

test("TCP server: handshake, store-and-forward batch, ACK, duplicates, unknown IMEI", async () => {
  const stored: StandardTelemetry[] = [];
  const seen = new Set<string>();
  const registry: DeviceRegistry = new Map([["350000000000001", { device_id: "MTR-SIM-0001", source: "simulated" }]]);
  const server = createIngestServer(registry, async (recs) => {
    for (const r of recs) { const k = dedupeKey(r); if (!seen.has(k)) { seen.add(k); stored.push(r); } }
  });
  server.listen(0);
  await once(server, "listening");
  const port = (server.address() as net.AddressInfo).port;

  // A device that was out of coverage for 3 hours uploads 3 stored records, newest first.
  const now = Date.now();
  const batch = [0, 90, 180].map((minAgo, i) => ({
    timestamp: new Date(now - minAgo * 60_000), latitude: -24.65 - i * 0.001, longitude: 25.90 + i * 0.001, satellites: 8,
  }));
  const c = net.connect(port);
  await once(c, "connect");
  c.write(encodeImei("350000000000001"));
  const [hello] = await once(c, "data");
  assert.deepEqual([...hello], [0x01]);
  const pkt = encodeAvlPacket(batch);
  c.write(pkt);
  const [ack] = await once(c, "data");
  assert.deepEqual(ack, ackFor(3));
  c.write(pkt); // device re-sends (e.g. it missed our ACK) → stored once
  await once(c, "data");
  c.end();

  assert.equal(stored.length, 3);
  assert.equal(stored[0].source, "simulated");
  assert.equal(stored[0].device_id, "MTR-SIM-0001");
  assert.ok(stored[0].timestamp < stored[2].timestamp, "processed chronologically");
  assert.deepEqual(stored.map((s) => s.is_historical_upload), [true, true, false]);

  const intruder = net.connect(port);
  await once(intruder, "connect");
  intruder.write(encodeImei("999999999999999"));
  const [no] = await once(intruder, "data");
  assert.deepEqual([...no], [0x00]);
  intruder.destroy();
  server.close();
});

test("crc16ibm matches the standard check value", () => {
  assert.equal(crc16ibm(Buffer.from("123456789", "ascii")), 0xbb3d);
});
