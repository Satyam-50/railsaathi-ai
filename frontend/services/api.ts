import stations from "../../data/stations.json";
export const names: Record<string, string> = Object.fromEntries(
  Object.entries(stations).map(([k, v]) => [k, String(v[0])]),
);
export function demo() {
  const day = new Date(Date.now() + 19800000).toISOString().slice(0, 10);
  return {
    source: "TATA",
    via: "HWH",
    dest: "NJP",
    first: "D101 · Steel Express",
    second: "D202 · Darjeeling Mail",
    mode: "Simulation",
    arrival: day + "T17:00",
    departure: day + "T19:45",
    delay: 0,
    onward: 0,
    walk: 25,
    bags: false,
    kids: false,
    pace: "Standard",
    age: 0 as number | null,
    fog: false,
    stamp: Date.now(),
  };
}
export type Trip = ReturnType<typeof demo> & {
  catalog?: "tag" | "railradar";
  boardDate?: string;
};
export type Selection = Pick<Trip,"first" | "second" | "source" | "dest" | "via" | "arrival" | "departure" | "boardDate" | "catalog"> & {
  start:string; end:string; firstName:string; secondName:string; interchange:string; available:number;
};
export type Risk = {
  arrival: string;
  departure: string;
  cutoff: string;
  assistance: number;
  spread: number | null;
  provider?: string;
  selection?: Selection;
  issue?: "conflict" | "missing";
  alternativesUnavailable?: boolean;
  available: number;
  needed: number;
  margin: number;
  quality: string;
  risk: string;
  catches: number | null;
  options: {
    name: string;
    departure: string;
    arrival: string;
    margin: number;
  }[];
};
export async function api<T>(path: string, data?: unknown): Promise<T> {
  const r = await fetch(
    (process.env.NEXT_PUBLIC_API_URL || "/api") + path,
    data
      ? {
          method: "POST",
          signal: AbortSignal.timeout(12000),
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(data),
        }
      : { signal: AbortSignal.timeout(12000) },
  );
  if (r.status === 503) {
    const body = await r.json().catch(() => null);
    const codes = ["inbound", "onward", "changed", "mismatch", "access", "quota"];
    throw Error(codes.includes(body?.reason) ? body.reason : "503");
  }
  if (!r.ok) throw Error(String(r.status));
  return r.json();
}
export const clock = (s: string) => s.slice(11, 16);
