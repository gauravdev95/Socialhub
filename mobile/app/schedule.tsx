import { useCallback, useState } from "react";
import { ScrollView, Text, Pressable } from "react-native";
import { useFocusEffect } from "expo-router";
import { api, ApiError } from "../services/api";
import { S } from "../theme/shared";
import { EmptyState } from "../components/EmptyState";
export default function Schedule() {
  const [jobs, setJobs] = useState<any[]>([]); const [err, setErr] = useState("");
  const load = useCallback(async () => { try { setJobs(await api.scheduled()); setErr(""); } catch (e) { setErr(e instanceof ApiError ? e.message : "Backend unreachable."); } }, []);
  useFocusEffect(useCallback(() => { load(); }, [load]));
  const cancel = async (id: string) => { await api.cancelScheduled(id); load(); };
  return (<ScrollView style={{ backgroundColor: "#12121a" }} contentContainerStyle={S.screen}>
    <Text style={S.title}>Scheduling Calendar</Text><Text style={S.sub}>All scheduled posts (Asia/Kolkata). A post is only marked published when a platform confirms it.</Text>
    {err ? <Text style={S.error}>{err}</Text> : null}
    {jobs.length === 0 ? <EmptyState title="Nothing scheduled" body="Schedule a post from the Create tab. It will appear here with its date and time." /> : null}
    {jobs.map((j) => (<Pressable key={j.id} style={S.card}><Text style={S.cardTitle}>{new Date(j.scheduled_at).toLocaleString("en-IN", { timeZone: "Asia/Kolkata" })}</Text><Text style={S.cardBody}>Post: {j.post_id.slice(0, 8)}… · Status: {j.status} · {j.timezone}</Text>{j.status === "scheduled" ? <Pressable onPress={() => cancel(j.id)}><Text style={{ color: "#ef4444", marginTop: 8, fontWeight: "700" }}>Cancel this scheduled post</Text></Pressable> : null}</Pressable>))}
    <Pressable style={S.btnSecondary} onPress={load}><Text style={S.btnText}>Refresh</Text></Pressable>
  </ScrollView>);
}
