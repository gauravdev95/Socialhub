import { View, Text, StyleSheet } from "react-native";
import { theme } from "../theme";
export function EmptyState({ title, body }: { title: string; body: string }) {
  return (<View style={s.box}><Text style={s.t}>{title}</Text><Text style={s.b}>{body}</Text></View>);
}
const s = StyleSheet.create({ box: { backgroundColor: theme.card, borderRadius: theme.radius, padding: 18, marginVertical: 8 }, t: { color: theme.text, fontWeight: "700", fontSize: 15 }, b: { color: theme.muted, marginTop: 6, lineHeight: 20 } });
