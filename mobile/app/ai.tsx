import { useState } from "react";
import { ScrollView, Text, TextInput, Pressable } from "react-native";
import { api, ApiError } from "../services/api";
import { S } from "../theme/shared";
export default function AI() {
  const [prompt, setPrompt] = useState(""); const [reply, setReply] = useState(""); const [err, setErr] = useState(""); const [loading, setLoading] = useState(false);
  const ask = async () => {
    if (!prompt.trim()) { setErr("Type a question or topic first."); return; }
    setLoading(true); setErr(""); setReply("");
    try { const r = await api.aiChat(prompt); setReply(r.reply || JSON.stringify(r)); }
    catch (e) { setErr(e instanceof ApiError ? `${e.message} (HTTP ${e.status})` : "AI request failed."); }
    finally { setLoading(false); }
  };
  const analyze = async () => {
    setLoading(true); setErr("");
    try { const r = await api.aiAnalyze(); setReply(JSON.stringify(r, null, 2)); }
    catch (e) { setErr(e instanceof ApiError ? e.message : "Analysis failed."); }
    finally { setLoading(false); }
  };
  return (<ScrollView style={{ backgroundColor: "#12121a" }} contentContainerStyle={S.screen}>
    <Text style={S.title}>AI Assistant</Text><Text style={S.sub}>Captions in Hindi, Hinglish or English, YouTube SEO, repurposing and performance analysis — powered by the backend OpenAI key. The key is never in this app.</Text>
    <TextInput style={[S.input, { minHeight: 100, textAlignVertical: "top" }]} multiline placeholder="Ask, e.g. 'Create an Instagram Reel caption for my new AI tools video'" placeholderTextColor="#9a9ab0" value={prompt} onChangeText={setPrompt} />
    {err ? <Text style={S.error}>{err}</Text> : null}
    <Pressable style={S.btn} onPress={ask} disabled={loading}><Text style={S.btnText}>{loading ? "Thinking…" : "Ask AI"}</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={analyze}><Text style={S.btnText}>Analyse my real performance</Text></Pressable>
    {reply ? <Pressable style={S.card}><Text style={S.cardBody}>{reply}</Text></Pressable> : null}
    <Text style={S.badge}>If OPENAI_API_KEY is not set on the backend, AI answers with a clear 503 message and invents nothing.</Text>
  </ScrollView>);
}
