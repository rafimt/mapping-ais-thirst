// Shared notes. Supabase when configured, otherwise this browser only (localStorage).
import { createClient } from "@supabase/supabase-js";
const url = import.meta.env.VITE_SUPABASE_URL, key = import.meta.env.VITE_SUPABASE_ANON_KEY;
const sb = url && key ? createClient(url, key) : null;
export const SHARED = !!sb;
const LS = "ais-notes";

export async function listNotes() {
  if (sb) {
    const { data, error } = await sb.from("notes").select("*").order("created_at", { ascending: false }).limit(1000);
    if (error) throw error;
    return data;
  }
  return JSON.parse(localStorage.getItem(LS) || "[]");
}

export async function addNote(n) {
  if (sb) {
    const { data, error } = await sb.from("notes").insert(n).select().single();
    if (error) throw error;
    return data;
  }
  const all = JSON.parse(localStorage.getItem(LS) || "[]");
  const row = { ...n, id: Date.now(), created_at: new Date().toISOString() };
  localStorage.setItem(LS, JSON.stringify([row, ...all]));
  return row;
}

const download = (name, type, text) => {
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(new Blob([text], { type })), download: name });
  a.click(); URL.revokeObjectURL(a.href);
};
const q = (s) => `"${String(s ?? "").replace(/"/g, '""')}"`;
export const exportCsv = (notes) => download("notes.csv", "text/csv",
  ["id,created_at,author,lat,lon,text", ...notes.map((n) => [n.id, n.created_at, q(n.author), n.lat, n.lon, q(n.text)].join(","))].join("\n"));
export const exportGeoJson = (notes) => download("notes.geojson", "application/geo+json", JSON.stringify({
  type: "FeatureCollection",
  features: notes.map(({ lat, lon, ...p }) => ({ type: "Feature", properties: p, geometry: { type: "Point", coordinates: [lon, lat] } })),
}));

// Admin = a Supabase Auth user. Security is enforced by row level security in docs/schema.sql, not by this UI.
export async function adminLogin(email, password) {
  const { error } = await sb.auth.signInWithPassword({ email, password });
  if (error) throw error;
}
export const adminLogout = () => sb.auth.signOut();
export function onAdminChange(cb) {
  if (!sb) return () => {};
  sb.auth.getSession().then(({ data }) => cb(!!data.session));
  const { data } = sb.auth.onAuthStateChange((_e, session) => cb(!!session));
  return () => data.subscription.unsubscribe();
}
export async function deleteNote(id) {
  // RLS silently deletes 0 rows for non-admins, so check the count.
  const { error, count } = await sb.from("notes").delete({ count: "exact" }).eq("id", id);
  if (error) throw error;
  if (!count) throw new Error("not allowed, or note already gone");
}
