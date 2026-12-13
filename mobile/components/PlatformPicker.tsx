import { View, Text, Pressable, StyleSheet } from "react-native";
import { theme } from "../theme";
export const PLATFORMS = ["instagram", "x", "facebook", "youtube"] as const;
export function PlatformPicker({ selected, onToggle }: { selected: string[]; onToggle: (p: string) => void }) {
  return (<View style={s.row}>{PLATFORMS.map((p) => { const on = selected.includes(p); return (
    <Pressable key={p} onPress={() => onToggle(p)} style={[s.chip, on && s.chipOn]}><Text style={[s.txt, on && s.txtOn]}>{p}</Text></Pressable>); })}</View>);
}
const s = StyleSheet.create({ row: { flexDirection: "row", flexWrap: "wrap", gap: 8 }, chip: { borderWidth: 1, borderColor: theme.cardBorder, borderRadius: 20, paddingHorizontal: 14, paddingVertical: 8 }, chipOn: { backgroundColor: theme.violet, borderColor: theme.violet }, txt: { color: theme.muted, textTransform: "capitalize" }, txtOn: { color: "#fff", fontWeight: "700" } });
