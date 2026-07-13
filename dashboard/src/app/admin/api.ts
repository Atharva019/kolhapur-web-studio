export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Lead = {
  id: string;
  name: string;
  phone: string | null;
  status: string;
  score: number | null;
  category: string | null;
  preview_url?: string | null;
  preview_status?: "pending" | "building" | "deployed" | "failed" | null;
};

export type Overview = {
  funnel: Record<string, number>;
  escaped: Record<string, number>;
  total: number;
  needs_human: Lead[];
  queue: Lead[];
};

export type Deal = {
  id: string;
  price: number;
  flex: Record<string, number>;
  status: string;
  created_at: string;
  packages: { name: string; price_min: number; price_max: number; features: Record<string, unknown> };
  leads: { id: string; name: string; phone: string; status: string };
};

export type LeadRow = Lead & {
  preview: { status: "pending" | "building" | "deployed" | "failed"; url: string | null } | null;
  deal: { id: string; price: number; status: string; payment_status: string | null } | null;
};

export type Autopilot = {
  built_today: number;
  target: number;
  batch: number;
  ready: number;
  building: number;
  remaining_cold: number;
};

export type Msg = { role: string; content: string };

export function api(path: string, password: string, init: RequestInit = {}) {
  return fetch(`${API}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", "X-Admin-Password": password, ...init.headers },
  });
}

export function waLink(phone: string | null): string | null {
  const digits = (phone ?? "").replace(/\D/g, "");
  return digits ? `https://wa.me/${digits}` : null;
}
