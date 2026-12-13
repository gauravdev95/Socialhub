import { useCallback, useState } from "react";
import { ScrollView, Text, Pressable, RefreshControl, View } from "react-native";
import { router, useFocusEffect } from "expo-router";
import { api, ApiError, isLoggedIn } from "../../services/api";
import { S } from "../../theme/shared";
import { StatCard } from "../../components/StatCard";
import { EmptyState } from "../../components/EmptyState";
export default function Home() {
  const [data, setData] = useState<any>(null); const [err, setErr] = useState(""); const [loading, setLoading] = useState(false);
  const load = useCallback(async () => {
    if (!isLoggedIn()) { router.replace("/(auth)/login"); return; }
    setLoading(true); setErr("");
    try { setData(await api.overview(true)); } catch (e) { setErr(e instanceof ApiError ? `${e.message} (HTTP ${e.status})` : "Backend unreachable."); }
    finally { setLoading(false); }
  }, []);
  useFocusEffect(useCallback(() => { load(); }, [load]));
  return (<ScrollView style={{ backgroundColor: "#12121a" }} contentContainerStyle={S.screen} refreshControl={<RefreshControl refreshing={loading} onRefresh={load} />}>
    <Text style={S.title}>Dashboard</Text><Text style={S.sub}>Gaurav With Ai — one place for your four platforms.</Text>
    <Text style={S.badge}>DEVELOPMENT MODE — sample figures below are SAMPLE DATA, not real statistics.</Text>
    {err ? <Text style={S.error}>{err}</Text> : null}
    {data ? (<>
      <View style={{ flexDirection: "row", gap: 10, marginTop: 12 }}><StatCard label="Connected accounts" value={String(data.connected_accounts)} sub="Instagram · X · Facebook · YouTube" /><StatCard label="Total followers" value={String(data.total_followers)} sub="Real total when accounts connect" /></View>
      <View style={{ flexDirection: "row", gap: 10, marginTop: 10 }}><StatCard label="Posts" value={String(data.total_posts)} sub={`${data.published_posts} published`} /><StatCard label="Total views" value={String(data.total_views)} sub="From stored analytics only" /></View>
      <Text style={[S.sub, { marginTop: 12 }]}>Last analytics sync: {data.last_synced_at || "never"}</Text>
      {data.sample ? <View style={S.card}><Text style={S.cardTitle}>Sample data (not real)</Text><Text style={S.cardBody}>Sample followers — Instagram {data.sample.followers.instagram}, X {data.sample.followers.x}, Facebook {data.sample.followers.facebook}, YouTube {data.sample.followers.youtube}. Sample 7-day views: {data.sample.views_7d}.</Text></View> : null}
    </>) : (!err ? <EmptyState title="No data yet" body="Connect an account to see real follower and view counts here. Nothing is fabricated." /> : null)}
    {data && data.connected_accounts === 0 ? <EmptyState title="No accounts connected" body="Go to Accounts and connect Instagram, X, Facebook or YouTube. Real OAuth needs developer apps — see Settings for what is still missing." /> : null}
    <Pressable style={S.btn} onPress={() => router.push("/(tabs)/create")}><Text style={S.btnText}>Create a post</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={() => router.push("/history")}><Text style={S.btnText}>Publishing history</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={() => router.push("/schedule")}><Text style={S.btnText}>Scheduling calendar</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={() => router.push("/ai")}><Text style={S.btnText}>AI Assistant</Text></Pressable>
  </ScrollView>);
}
