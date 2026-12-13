import { View, Text, StyleSheet } from "react-native";
import { theme } from "../theme";
export function StatCard({ label, value, sub }: { label: string; value: string; sub?: string }) {
  return (<View style={s.card}><Text style={s.label}>{label}</Text><Text style={s.value}>{value}</Text>{sub ? <Text style={s.sub}>{sub}</Text> : null}</View>);
}
const s = StyleSheet.create({ card: { flex: 1, backgroundColor: theme.card, borderColor: theme.cardBorder, borderWidth: 1, borderRadius: theme.radius, padding: 14, minWidth: 150 }, label: { color: theme.muted, fontSize: 12 }, value: { color: theme.text, fontSize: 22, fontWeight: "700", marginTop: 4 }, sub: { color: theme.muted, fontSize: 11, marginTop: 2 } });
