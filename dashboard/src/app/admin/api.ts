export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Lead = {
  id: string;
  name: string;
  phone: string | null;
  status: string;
  score: number | null;
  category: string | null;
  language?: string | null;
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

// ---------- first-touch prefill (cold outreach only — zero LLM, playbook rules:
// sender named, preview link, no prices, STOP line; unique per lead via name +
// category + a variant picked deterministically from the lead id) ----------

const SENDER = process.env.NEXT_PUBLIC_OPERATOR_NAME ?? "Atharva";
// leads.language defaults to 'mr' in the DB for every import, so it can't express a
// choice — outreach language is a global dial instead (en until Marathi converts better)
const OUTREACH_LANG = process.env.NEXT_PUBLIC_OUTREACH_LANG ?? "en";
const STOP_LINE = "Reply STOP / नको असल्यास STOP";
const CATEGORY_MR: Record<string, string> = { cafe: "कॅफे", restaurant: "रेस्टॉरंट", resort: "रिसॉर्ट" };

function pick<T>(arr: T[], seed: string): T {
  let h = 0;
  for (const c of seed) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  return arr[h % arr.length];
}

export function firstTouchMessage(lead: Lead, previewUrl: string): string {
  const cat = (lead.category ?? "").trim().toLowerCase();
  const lang = OUTREACH_LANG;
  if (lang === "en") {
    const body = pick(
      [
        `Hi, I'm ${SENDER} — I build websites for local businesses in Kolhapur. A sample website for ${lead.name} is already live, take a look: ${previewUrl}\nIf you like it, everything can be customised for your ${cat || "business"}.`,
        `Hi, this is ${SENDER}, a web developer from Kolhapur. I made a sample website for ${lead.name} — see it here: ${previewUrl}\nOpen it on your phone and tell me what you think.`,
      ],
      lead.id,
    );
    return `${body}\n${STOP_LINE}`;
  }
  if (lang === "hi") {
    const body = pick(
      [
        `नमस्ते 🙏 मैं ${SENDER}, कोल्हापुर में लोकल बिज़नेस के लिए वेबसाइट बनाता हूँ। ${lead.name} के लिए एक सैंपल वेबसाइट पहले से तैयार है — यहाँ देखें: ${previewUrl}\nपसंद आए तो बताइए, आपके हिसाब से सब बदलाव हो जाएँगे।`,
        `नमस्ते, मैं ${SENDER} — कोल्हापुर का वेब डेवलपर हूँ। ${lead.name} का नाम देखकर एक सैंपल वेबसाइट बनाई है: ${previewUrl}\nएक बार मोबाइल पर खोलकर देखिए, अच्छी लगे तो आगे बात करते हैं।`,
      ],
      lead.id,
    );
    return `${body}\n${STOP_LINE}`;
  }
  const catMr = CATEGORY_MR[cat] ?? "व्यवसाय";
  const body = pick(
    [
      `नमस्कार 🙏 मी ${SENDER}, कोल्हापुरात लोकल व्यवसायांसाठी वेबसाईट बनवतो. ${lead.name}साठी वेबसाईटचा नमुना आधीच तयार आहे — इथे बघा: ${previewUrl}\nआवडला तर सांगा, तुमच्या ${catMr}प्रमाणे फोटो-मेन्यू सगळं बदलता येईल.`,
      `नमस्कार, मी ${SENDER} — कोल्हापुरातच वेबसाईट बनवण्याचं काम करतो. ${lead.name}साठी एक नमुना वेबसाईट बनवली आहे: ${previewUrl}\nएकदा मोबाईलवर उघडून बघा, आवडली तर पुढे बोलू.`,
      `नमस्कार 🙏 ${SENDER} इथून — कोल्हापुरात वेबसाईट डेव्हलपर आहे. तुमच्या ${catMr}साठी (${lead.name}) एक तयार नमुना इथे आहे: ${previewUrl}\nबघून काय वाटतं ते नक्की सांगा.`,
    ],
    lead.id,
  );
  return `${body}\n${STOP_LINE}`;
}

/** WhatsApp link with the first touch pre-loaded; plain chat link when no live preview. */
export function waOutreachLink(lead: Lead): string | null {
  if (lead.status === "OPTED_OUT") return null;
  const plain = waLink(lead.phone);
  if (!plain || !lead.preview_url) return plain;
  return `${plain}?text=${encodeURIComponent(firstTouchMessage(lead, lead.preview_url))}`;
}
