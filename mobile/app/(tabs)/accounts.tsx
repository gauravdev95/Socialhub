import { useCallback, useState } from "react";
import { ScrollView, Text, Pressable, Alert } from "react-native";
import { useFocusEffect } from "expo-router";
import { api, ApiError } from "../../services/api";
import { S } from "../../theme/shared";
import { EmptyState } from "../../components/EmptyState";
const PLATS = ["instagram", "x", "facebook", "youtube"];
export default function Accounts() {
  const [accounts, setAccounts] = useState<any[]>([]); const [err, setErr] = useState(""); const [msg, setMsg] = useState("");
  const load = useCallback(async () => { try { setAccounts(await api.accounts()); setErr(""); } catch (e) { setErr(e instanceof ApiError ? e.message : "Backend unreachable."); } }, []);
  useFocusEffect(useCallback(() => { load(); }, [load]));
  const connect = async (p: string) => {
    setMsg("");
    try { const r = await api.connectAccount(p); Alert.alert("Open this link to authorise", r.authorization_url); }
    catch (e) { setMsg(e instanceof ApiError ? `${p}: ${e.message} (HTTP ${e.status})` : "Connect failed."); }
  };
  const disconnect = async (id: string) => { await api.disconnectAccount(id); load(); };
  return (<ScrollView style={{ backgroundColor: "#12121a" }} contentContainerStyle={S.screen}>
    <Text style={S.title}>Connected Accounts</Text><Text style={S.sub}>Official OAuth only. No passwords are ever stored here.</Text>
    {err ? <Text style={S.error}>{err}</Text> : null}{msg ? <Text style={S.error}>{msg}</Text> : null}
    {accounts.length === 0 ? <EmptyState title="No accounts connected yet" body="Tap a platform below to start OAuth. Until the developer apps and API keys are configured, the backend will answer with a clear not-configured message — it will never pretend an account is connected." /> : null}
    {accounts.map((a) => (<Pressable key={a.id} style={S.card} onLongPress={() => disconnect(a.id)}><Text style={S.cardTitle}>{a.platform} — {a.username || a.display_name || "connected"}</Text><Text style={S.cardBody}>Status: {a.status} · Followers: {a.followers_count ?? "unknown"}{"\n"}Long-press to disconnect.</Text></Pressable>))}
    {PLATS.map((p) => (<Pressable key={p} style={S.btnSecondary} onPress={() => connect(p)}><Text style={S.btnText}>Connect {p}</Text></Pressable>))}
  </ScrollView>);
}
