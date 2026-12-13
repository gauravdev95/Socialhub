import { Tabs } from "expo-router";
import { Text, type ColorValue } from "react-native";
function TabIcon({ label, color }: { label: string; color: ColorValue }) {
  return <Text style={{ color, fontSize: 11, fontWeight: "700" }}>{label}</Text>;
}
TabIcon.displayName = "TabIcon";
export default function TabsLayout() {
  const icon = (label: string) => {
    const Icon = ({ color }: { color: ColorValue }) => <TabIcon label={label} color={color} />;
    Icon.displayName = `TabIcon_${label}`;
    return Icon;
  };
  return (<Tabs screenOptions={{ headerStyle: { backgroundColor: "#12121a" }, headerTintColor: "#f2f2f7", tabBarStyle: { backgroundColor: "#1c1c28", borderTopColor: "#2c2c3e" }, tabBarActiveTintColor: "#7c5cff", tabBarInactiveTintColor: "#9a9ab0" }}>
    <Tabs.Screen name="index" options={{ title: "Home", tabBarIcon: icon("Home") }} />
    <Tabs.Screen name="accounts" options={{ title: "Accounts", tabBarIcon: icon("Accts") }} />
    <Tabs.Screen name="create" options={{ title: "Create", tabBarIcon: icon("Create") }} />
    <Tabs.Screen name="analytics" options={{ title: "Analytics", tabBarIcon: icon("Stats") }} />
    <Tabs.Screen name="settings" options={{ title: "Settings", tabBarIcon: icon("Setup") }} />
  </Tabs>);
}
