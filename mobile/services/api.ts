/** API client for the FastAPI backend. Base URL is configurable in Settings
 *  (stored locally) and defaults to the live Render backend
 *  https://socialhub-ai-backend.onrender.com. For local dev, override it in
 *  Settings to http://10.0.2.2:8000 (Android emulator) or your LAN IP.
 *  The OpenAI key is NEVER sent from or stored in this app. */
import * as SecureStore from "expo-secure-store";
export const DEFAULT_API_URL = "https://socialhub-ai-backend.onrender.com";
let baseUrl = DEFAULT_API_URL;
let token: string | null = null;
export async function initApi() {
  baseUrl = (await SecureStore.getItemAsync("api_url")) || DEFAULT_API_URL;
  token = await SecureStore.getItemAsync("access_token");
}
export function getBaseUrl() { return baseUrl; }
export async function setBaseUrl(url: string) { baseUrl = url.replace(/\/$/, ""); await SecureStore.setItemAsync("api_url", baseUrl); }
export async function setToken(t: string | null) { token = t; if (t) await SecureStore.setItemAsync("access_token", t); else await SecureStore.deleteItemAsync("access_token"); }
export function isLoggedIn() { return !!token; }
export class ApiError extends Error { constructor(public status: number, message: string) { super(message); } }
async function req(path: string, opts: RequestInit = {}) {
  const res = await fetch(baseUrl + path, { ...opts, headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}), ...(opts.headers || {}) } });
  const text = await res.text();
  let data: any = null; try { data = JSON.parse(text); } catch { data = { detail: text }; }
  if (!res.ok) throw new ApiError(res.status, data?.detail || `Request failed (${res.status})`);
  return data;
}
export const api = {
  health: () => req("/health"),
  register: (email: string, password: string) => req("/api/auth/register", { method: "POST", body: JSON.stringify({ email, password }) }).then(async (d) => { await setToken(d.access_token); return d; }),
  login: (email: string, password: string) => req("/api/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }).then(async (d) => { await setToken(d.access_token); return d; }),
  logout: async () => { await setToken(null); },
  me: () => req("/api/auth/me"),
  accounts: () => req("/api/accounts"),
  connectAccount: (platform: string) => req(`/api/accounts/${platform}/connect`, { method: "POST" }),
  disconnectAccount: (id: string) => req(`/api/accounts/${id}`, { method: "DELETE" }),
  overview: (sample = false) => req(`/api/analytics/overview${sample ? "?sample=true" : ""}`),
  posts: () => req("/api/posts"),
  createPost: (body: any) => req("/api/posts", { method: "POST", body: JSON.stringify(body) }),
  updatePost: (id: string, body: any) => req(`/api/posts/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  deletePost: (id: string) => req(`/api/posts/${id}`, { method: "DELETE" }),
  publishPost: (id: string, simulate: boolean) => req(`/api/posts/${id}/publish?simulate=${simulate}`, { method: "POST" }),
  uploadMedia: async (postId: string, uri: string, name: string, mime: string) => {
    const fd = new FormData(); fd.append("file", { uri, name, type: mime } as any);
    const res = await fetch(`${baseUrl}/api/posts/${postId}/media`, { method: "POST", headers: token ? { Authorization: `Bearer ${token}` } : {}, body: fd });
    const data = await res.json(); if (!res.ok) throw new ApiError(res.status, data?.detail || "Upload failed"); return data;
  },
  schedule: (body: any) => req("/api/scheduler", { method: "POST", body: JSON.stringify(body) }),
  scheduled: () => req("/api/scheduler"),
  cancelScheduled: (id: string) => req(`/api/scheduler/${id}`, { method: "DELETE" }),
  usage: () => req("/api/usage/overview"),
  aiCaption: (prompt: string, language: string, platform?: string) => req("/api/ai/caption", { method: "POST", body: JSON.stringify({ prompt, language, platform }) }),
  aiChat: (prompt: string) => req("/api/ai/chat", { method: "POST", body: JSON.stringify({ prompt }) }),
  aiAnalyze: () => req("/api/ai/analyze-performance", { method: "POST", body: JSON.stringify({}) }),
};
