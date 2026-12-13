import { useState } from "react";
import { View, Text, TextInput, Pressable, Alert } from "react-native";
import { router } from "expo-router";
import { useForm, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { api, ApiError } from "../../services/api";
import { S } from "../../theme/shared";
const schema = z.object({ email: z.string().email("Enter a valid email"), password: z.string().min(8, "Password must be at least 8 characters") });
export default function Login() {
  const { control, handleSubmit, formState: { errors } } = useForm({ resolver: zodResolver(schema), defaultValues: { email: "", password: "" } });
  const [loading, setLoading] = useState(false); const [err, setErr] = useState("");
  const submit = async (v: { email: string; password: string }) => {
    setLoading(true); setErr("");
    try { await api.login(v.email, v.password); router.replace("/(tabs)"); }
    catch (e) { setErr(e instanceof ApiError ? e.message : "Could not reach the backend. Check the API URL in Settings."); }
    finally { setLoading(false); }
  };
  const register = async (v: { email: string; password: string }) => {
    setLoading(true); setErr("");
    try { await api.register(v.email, v.password); Alert.alert("Account created", "You are signed in."); router.replace("/(tabs)"); }
    catch (e) { setErr(e instanceof ApiError ? e.message : "Registration failed."); }
    finally { setLoading(false); }
  };
  return (<View style={S.screen}><Text style={S.title}>SocialHub AI</Text><Text style={S.sub}>Sign in to your private account. Your data stays on your own backend.</Text>
    <Controller control={control} name="email" render={({ field }) => (<TextInput style={S.input} placeholder="Email" placeholderTextColor="#9a9ab0" autoCapitalize="none" keyboardType="email-address" value={field.value} onChangeText={field.onChange} />)} />
    {errors.email ? <Text style={S.error}>{errors.email.message}</Text> : null}
    <Controller control={control} name="password" render={({ field }) => (<TextInput style={S.input} placeholder="Password (min 8 characters)" placeholderTextColor="#9a9ab0" secureTextEntry value={field.value} onChangeText={field.onChange} />)} />
    {errors.password ? <Text style={S.error}>{errors.password.message}</Text> : null}
    {err ? <Text style={S.error}>{err}</Text> : null}
    <Pressable style={S.btn} onPress={() => { void handleSubmit(submit)(); }} disabled={loading}><Text style={S.btnText}>{loading ? "Signing in…" : "Sign in"}</Text></Pressable>
    <Pressable style={S.btnSecondary} onPress={() => { void handleSubmit(register)(); }} disabled={loading}><Text style={S.btnText}>Create account</Text></Pressable>
    <Text style={S.badge}>DEVELOPMENT MODE — use the backend on your own machine first.</Text></View>);
}
