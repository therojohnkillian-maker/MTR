/**
 * Teltonika Codec 8 TCP ingestion server (Phase 2 integration spike).
 *
 * - Accepts only IMEIs present in the device registry (device authentication).
 * - Acknowledges records only after the sink has stored them, so unacknowledged
 *   records stay on the device and are re-sent (store-and-forward safety).
 * - Simulated devices are marked by the registry, never by anything the device sends.
 *
 * Run:  node src/server.ts   (env: MTR_INGEST_PORT, MTR_DEVICE_REGISTRY, MTR_TELEMETRY_OUT)
 */
import net from "node:net";
import { appendFile, readFile } from "node:fs/promises";
import { parseImei, frameLength, parseAvlPacket, ackFor, toStandardTelemetry, Codec8Error } from "./adapters/teltonika-codec8.ts";
import type { StandardTelemetry } from "./telemetry.ts";

export interface RegisteredDevice { device_id: string; source: "device" | "simulated"; }
export type DeviceRegistry = Map<string, RegisteredDevice>;
export type TelemetrySink = (records: StandardTelemetry[]) => Promise<void>;

export interface IngestLog { (event: string, detail: Record<string, unknown>): void }

export function createIngestServer(registry: DeviceRegistry, sink: TelemetrySink, log: IngestLog = () => {}): net.Server {
  return net.createServer((sock) => {
    let buf = Buffer.alloc(0);
    let imei: string | null = null;
    let busy = false;
    sock.setTimeout(5 * 60_000, () => sock.destroy());

    const pump = async () => {
      if (busy) return;
      busy = true;
      try {
        while (true) {
          if (!imei) {
            const h = parseImei(buf);
            if (!h) break;
            buf = buf.subarray(h.bytesUsed);
            const dev = registry.get(h.imei);
            if (!dev) { log("rejected", { imei: h.imei }); sock.end(Buffer.from([0x00])); return; }
            imei = h.imei;
            log("accepted", { imei, source: dev.source });
            sock.write(Buffer.from([0x01]));
            continue;
          }
          const need = frameLength(buf);
          if (need == null || buf.length < need) break;
          const frame = buf.subarray(0, need);
          buf = buf.subarray(need);
          const pkt = parseAvlPacket(frame);
          if (!pkt.crcOk) { log("crc_error", { imei }); sock.write(ackFor(0)); continue; }
          const dev = registry.get(imei)!;
          const now = new Date();
          const out = pkt.records
            .map((r) => toStandardTelemetry(r, imei!, now, { source: dev.source }))
            .map((t) => ({ ...t, device_id: dev.device_id }))
            .sort((a, b) => a.timestamp.localeCompare(b.timestamp)); // chronological processing
          await sink(out);
          log("stored", { imei, records: out.length, historical: out.filter((t) => t.is_historical_upload).length });
          sock.write(ackFor(pkt.records.length));
        }
      } catch (e) {
        log("protocol_error", { imei, error: e instanceof Codec8Error ? e.message : String(e) });
        sock.destroy();
      } finally {
        busy = false;
      }
    };

    sock.on("data", (chunk) => { buf = Buffer.concat([buf, chunk]); void pump(); });
    sock.on("error", () => {});
  });
}

/** Duplicate detection: the same device + GPS timestamp + position is stored once. */
export function dedupeKey(t: StandardTelemetry): string {
  return `${t.device_identifier}|${t.timestamp}|${t.latitude}|${t.longitude}`;
}

export function jsonlSink(path: string): TelemetrySink {
  const seen = new Set<string>();
  return async (records) => {
    const fresh = records.filter((t) => { const k = dedupeKey(t); if (seen.has(k)) return false; seen.add(k); return true; });
    if (fresh.length) await appendFile(path, fresh.map((t) => JSON.stringify(t)).join("\n") + "\n");
  };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const port = Number(process.env.MTR_INGEST_PORT ?? 5027);
  const regPath = process.env.MTR_DEVICE_REGISTRY ?? "devices.json";
  const out = process.env.MTR_TELEMETRY_OUT ?? "telemetry.jsonl";
  const reg: DeviceRegistry = new Map(Object.entries(JSON.parse(await readFile(regPath, "utf8"))));
  createIngestServer(reg, jsonlSink(out), (e, d) => console.log(new Date().toISOString(), e, JSON.stringify(d)))
    .listen(port, () => console.log(`MTR Codec 8 ingest listening on :${port} (${reg.size} registered devices)`));
}
