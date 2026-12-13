import { Stack } from "expo-router";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { initApi } from "../services/api";
const qc = new QueryClient();
export default function RootLayout() {
  const [ready, setReady] = useState(false);
  useEffect(() => { initApi().finally(() => setReady(true)); }, []);
  if (!ready) return null;
  return (<QueryClientProvider client={qc}><Stack screenOptions={{ headerStyle: { backgroundColor: "#12121a" }, headerTintColor: "#f2f2f7", headerTitleStyle: { fontWeight: "700" } }}>
    <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
    <Stack.Screen name="(auth)/login" options={{ title: "Sign in" }} />
    <Stack.Screen name="ai" options={{ title: "AI Assistant" }} />
    <Stack.Screen name="history" options={{ title: "Publishing History" }} />
    <Stack.Screen name="schedule" options={{ title: "Scheduling Calendar" }} />
  </Stack></QueryClientProvider>);
}
