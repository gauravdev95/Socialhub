import { create } from "zustand";
type Prefs = { apiUrl: string; demoMode: boolean; setApiUrl: (u: string) => void; setDemoMode: (v: boolean) => void };
export const usePrefs = create<Prefs>()((set) => ({
  apiUrl: "http://10.0.2.2:8000", demoMode: true,
  setApiUrl: (apiUrl) => set({ apiUrl }), setDemoMode: (demoMode) => set({ demoMode }),
}));
