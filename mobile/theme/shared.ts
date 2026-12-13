import { StyleSheet } from "react-native";
import { theme } from "./index";
export const S = StyleSheet.create({
  screen: { flex: 1, backgroundColor: theme.bg, padding: 16 },
  title: { color: theme.text, fontSize: 24, fontWeight: "800" },
  sub: { color: theme.muted, marginTop: 4, lineHeight: 20 },
  btn: { backgroundColor: theme.violet, borderRadius: 12, padding: 14, alignItems: "center", marginTop: 12 },
  btnSecondary: { backgroundColor: theme.card, borderWidth: 1, borderColor: theme.cardBorder, borderRadius: 12, padding: 14, alignItems: "center", marginTop: 12 },
  btnText: { color: "#fff", fontWeight: "700" },
  input: { backgroundColor: theme.card, borderWidth: 1, borderColor: theme.cardBorder, borderRadius: 12, color: theme.text, padding: 12, marginTop: 10, minHeight: 48 },
  card: { backgroundColor: theme.card, borderWidth: 1, borderColor: theme.cardBorder, borderRadius: theme.radius, padding: 14, marginTop: 10 },
  cardTitle: { color: theme.text, fontWeight: "700", fontSize: 15 },
  cardBody: { color: theme.muted, marginTop: 4, lineHeight: 20 },
  error: { color: theme.red, marginTop: 8 },
  badge: { color: theme.amber, fontWeight: "700", fontSize: 12, marginTop: 6 },
});
