import { useState } from "react";
import { ScrollView, Text, TextInput, Pressable, Alert, Image } from "react-native";
import * as ImagePicker from "expo-image-picker";
import { useForm, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { api, ApiError } from "../../services/api";
import { S } from "../../theme/shared";
import { PlatformPicker } from "../../components/PlatformPicker";
const schema = z.object({ caption: z.string().min(1, "Caption is required").max(10000), title: z.string().max(255).optional() });
export default function Create() {
  const { control, handleSubmit, formState: { errors } } = useForm({ resolver: zodResolver(schema), defaultValues: { caption: "", title: "" } });
  const [platforms, setPlatforms] = useState<string[]>([]);
  const [imageUri, setImageUri] = useState<string | null>(null);
  const [postId, setPostId] = useState<string | null>(null);
  const [status, setStatus] = useState(""); const [err, setErr] = useState("");
  const toggle = (p: string) => setPlatforms((s) => (s.includes(p) ? s.filter((x) => x !== p) : [...s, p]));
  const pickImage = async () => {
    const r = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ["images", "videos"], quality: 0.8 });
    if (!r.canceled && r.assets[0]) setImageUri(r.assets[0].uri);
  };
  const save = async (v: { caption: string; title?: string }) => {
    setErr(""); setStatus("");
    try {
      const p = await api.createPost({ caption: v.caption, title: v.title || undefined, platform_targets: platforms, idempotency_key: `app-${Date.now()}` });
      setPostId(p.id); setStatus(`Draft saved (id ${p.id.slice(0, 8)}…).`);
      if (imageUri) { await api.uploadMedia(p.id, imageUri, "upload.jpg", "image/jpeg"); setStatus("Draft saved and image uploaded to the backend."); }
    } catch (e) { setErr(e instanceof ApiError ? e.message : "Save failed — is the backend running?"); }
  };
  const doPublish = async (simulate: boolean) => {
    if (!postId) { setErr("Save the draft first."); return; }
    try { const r = await api.publishPost(postId, simulate); Alert.alert(simulate ? "Simulated only" : "Publish result", r.detail); setStatus(r.detail); }
    catch (e) { setErr(e instanceof ApiError ? `${e.message} (HTTP ${e.status})` : "Publish failed."); }
  };
  const schedule = async () => {
    if (!postId) { setErr("Save the draft first."); return; }
    try { await api.schedule({ post_id: postId, scheduled_at: new Date(Date.now() + 3600_000).toISOString(), timezone: "Asia/Kolkata" }); setStatus("Scheduled for 1 hour from now (Asia/Kolkata). Edit the time in Scheduling Calendar."); }
    catch (e) { setErr(e instanceof ApiError ? e.message : "Scheduling failed."); }
  };
  const aiCaption = async () => {
    try { const r = await api.aiCaption("a new AI tools video for students", "Hinglish", platforms[0]); Alert.alert("AI captions", JSON.stringify(r, null, 2).slice(0, 800)); }
    catch (e) { Alert.alert("AI not available", e instanceof ApiError ? `${e.message} (HTTP ${e.status})` : "AI failed."); }
  };
  return (<ScrollView style={{ backgroundColor: "#12121a" }} contentContainerStyle={S.screen}>
    <Text style={S.title}>Create Post</Text><Text style={S.sub}>Write once, preview per platform, then publish or schedule. Real publishing needs connected accounts.</Text>
    <Text style={[S.sub, { marginTop: 10, fontWeight: "700", color: "#f2f2f7" }]}>Platforms</Text>
    <PlatformPicker selected={platforms} onToggle={toggle} />
    {platforms.length === 0 ? <Text style={S.badge}>Select at least one platform to publish or simulate.</Text> : null}
    <Controller control={control} name="title" render={({ field }) => (<TextInput style={S.input} placeholder="Title (optional, used for YouTube)" placeholderTextColor="#9a9ab0" value={field.value} onChangeText={field.onChange} />)} />
    <Controller control={control} name="caption" render={({ field }) => (<TextInput style={[S.input, { minHeight: 120, textAlignVertical: "top" }]} placeholder="Write your caption…" placeholderTextColor="#9a9ab0" multiline value={field.value} onChangeText={field.onChange} />)} />
    {errors.caption ? <Text style={S.error}>{errors.caption.message}</Text> : null}
    <Text style={S.sub}>{280 - 0} characters are not enforced here — each platform validates its own limits on publish.</Text>
    <Pressable style={S.btnSecondary} onPress={pickImage}><Text style={S.btnText}>{imageUri ? "Image selected — tap to change" : "Pick image / video"}</Text></Pressable>
    {imageUri ? <Image source={{ uri: imageUri }} style={{ width: "100%", height: 200, borderRadius: 12, marginTop: 10 }} /> : null}
    {status ? <Text style={{ color: "#22c55e", marginTop: 8 }}>{status}</Text> : null}
    {err ? <Text style={S.error}>{err}</Text> : null}
    <Pressable style={S.btn} onPress={() => { void handleSubmit(save)(); }}><Text style={S.btnText}>Save draft</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={aiCaption}><Text style={S.btnText}>Generate AI caption (Hinglish)</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={schedule}><Text style={S.btnText}>Schedule (+1 hour)</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={() => doPublish(true)}><Text style={S.btnText}>Simulate publish (SIMULATED — not published)</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={() => doPublish(false)}><Text style={S.btnText}>Publish for real</Text></Pressable>
  </ScrollView>);
}
