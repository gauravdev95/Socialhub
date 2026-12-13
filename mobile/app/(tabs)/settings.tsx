import { useState, useEffect } from "react";
import { ScrollView, Text, TextInput, Pressable, Alert } from "react-native";
import { router } from "expo-router";
import * as SecureStore from "expo-secure-store";
import { api, getBaseUrl, setBaseUrl, setToken } from "../../services/api";
import { S } from "../../theme/shared";
import { usePrefs } from "../../stores/useStore";
export default function Settings() {
  const [url, setUrl] = useState(getBaseUrl());
  const [usage, setUsage] = useState<any>(null);
  const { demoMode, setDemoMode } = usePrefs();
  useEffect(() => { api.usage().then(setUsage).catch(() => null); }, []);
  const saveUrl = async () => { await setBaseUrl(url); await SecureStore.setItemAsync("api_url", url); Alert.alert("Saved", "API base URL updated. Restart the app screen to reconnect."); };
  const logout = async () => { await setToken(null); router.replace("/(auth)/login"); };
  return (<ScrollView style={{ backgroundColor: "#12121a" }} contentContainerStyle={S.screen}>
    <Text style={S.title}>Settings</Text><Text style={S.sub}>Backend connection, preferences and what is still missing for real publishing.</Text>
    <Text style={[S.sub, { marginTop: 12, fontWeight: "700", color: "#f2f2f7" }]}>API base URL</Text>
    <TextInput style={S.input} value={url} onChangeText={setUrl} autoCapitalize="none" placeholder="https://socialhub-ai-backend.onrender.com" placeholderTextColor="#9a9ab0" />
    <Text style={S.sub}>Default: https://socialhub-ai-backend.onrender.com (live backend). For local dev only: emulator http://10.0.2.2:8000 or your computer LAN IP, e.g. http://192.168.1.5:8000 — never use localhost as the production URL.</Text>
    <Pressable style={S.btn} onPress={saveUrl}><Text style={S.btnText}>Save API URL</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={() => setDemoMode(!demoMode)}><Text style={S.btnText}>Development mode: {demoMode ? "ON" : "OFF"} (tap to toggle)</Text></Pressable>
    <Pressable style={S.card} onPress={() => Alert.alert("Still needed for real publishing", "1. Meta developer app (Instagram + Facebook Page)\n2. X developer app + paid API tier for writes\n3. Google Cloud OAuth (YouTube Data API v3) + quota\n4. OPENAI_API_KEY on the backend\nSee docs/oauth-setup.md in the repo.") }><Text style={S.cardTitle}>What is still needed for real publishing?</Text><Text style={S.cardBody}>Tap to see the exact developer-app and credential checklist.</Text></Pressable>
    {usage ? <Pressable style={S.card}><Text style={S.cardTitle}>API usage</Text><Text style={S.cardBody}>Calls by platform: {JSON.stringify(usage.calls_by_platform)}{"\n"}Quotas are provider-defined and are not assumed here.</Text></Pressable> : null}
    <Pressable style={[S.btnSecondary, { borderColor: "#ef4444" }]} onPress={logout}><Text style={[S.btnText, { color: "#ef4444" }]}>Log out</Text></Pressable>
  </ScrollView>);
}
