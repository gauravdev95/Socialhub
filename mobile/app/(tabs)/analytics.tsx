import { useCallback, useState } from "react";
import { ScrollView, Text, Pressable } from "react-native";
import { useFocusEffect } from "expo-router";
import { api, ApiError } from "../../services/api";
import { S } from "../../theme/shared";
import { StatCard } from "../../components/StatCard";
import { EmptyState } from "../../components/EmptyState";
export default function Analytics() {
  const [data, setData] = useState<any>(null); const [err, setErr] = useState("");
  const load = useCallback(async () => { try { setData(await api.overview(true)); setErr(""); } catch (e) { setErr(e instanceof ApiError ? e.message : "Backend unreachable."); } }, []);
  useFocusEffect(useCallback(() => { load(); }, [load]));
  const sync = async () => { try { const r = await api.overview(false); setData(r); } catch (e) { setErr(e instanceof ApiError ? `${e.message} (HTTP ${e.status})` : "Sync failed."); } };
  return (<ScrollView style={{ backgroundColor: "#12121a" }} contentContainerStyle={S.screen}>
    <Text style={S.title}>Analytics</Text><Text style={S.sub}>Only stored, real metrics are shown as real. Anything else is labelled SAMPLE DATA.</Text>
    <Text style={S.badge}>SAMPLE DATA is shown below for UI development only.</Text>
    {err ? <Text style={S.error}>{err}</Text> : null}
    {data ? (<>
      <StatCard label="Total views (stored)" value={String(data.total_views)} sub={`Last sync: ${data.last_synced_at || "never"}`} />
      <StatCard label="Followers (real total)" value={String(data.total_followers)} sub={`${data.connected_accounts} account(s) connected`} />
      {data.sample ? <Pressable style={S.card}><Text style={S.cardTitle}>Sample — 7-day views: {data.sample.views_7d}</Text><Text style={S.cardBody}>Sample engagement rate: {data.sample.engagement_rate}. This is NOT your real performance.</Text></Pressable> : null}
    </>) : <EmptyState title="No analytics yet" body="Connect an account and run a sync. Until then this screen stays empty rather than inventing numbers." />}
    <Pressable style={S.btn} onPress={sync}><Text style={S.btnText}>Refresh from backend</Text></Pressable>
  </ScrollView>);
}
