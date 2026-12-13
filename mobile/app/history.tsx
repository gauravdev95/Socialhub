import { useCallback, useState } from "react";
import { ScrollView, Text, Pressable } from "react-native";
import { useFocusEffect } from "expo-router";
import { api, ApiError } from "../services/api";
import { S } from "../theme/shared";
import { EmptyState } from "../components/EmptyState";
export default function History() {
  const [posts, setPosts] = useState<any[]>([]); const [err, setErr] = useState("");
  const load = useCallback(async () => { try { setPosts(await api.posts()); setErr(""); } catch (e) { setErr(e instanceof ApiError ? e.message : "Backend unreachable."); } }, []);
  useFocusEffect(useCallback(() => { load(); }, [load]));
  return (<ScrollView style={{ backgroundColor: "#12121a" }} contentContainerStyle={S.screen}>
    <Text style={S.title}>Publishing History</Text><Text style={S.sub}>Every post and its real status. Simulated jobs are labelled SIMULATED and are never shown as published.</Text>
    {err ? <Text style={S.error}>{err}</Text> : null}
    {posts.length === 0 ? <EmptyState title="No posts yet" body="Create your first post from the Create tab." /> : null}
    {posts.map((p) => (<Pressable key={p.id} style={S.card}><Text style={S.cardTitle}>{p.title || "Untitled post"}</Text><Text style={S.cardBody}>{p.caption}{"\n"}Status: {p.status}{p.scheduled_at ? ` · Scheduled: ${p.scheduled_at}` : ""}{p.published_at ? ` · Published: ${p.published_at}` : ""}</Text></Pressable>))}
    <Pressable style={S.btnSecondary} onPress={load}><Text style={S.btnText}>Refresh</Text></Pressable>
  </ScrollView>);
}
