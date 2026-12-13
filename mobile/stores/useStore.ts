import { create } from "zustand";
type Prefs = { apiUrl: string; demoMode: boolean; setApiUrl: (u: string) => void; setDemoMode: (v: boolean) => void };
export const usePrefs = create<Prefs>()((set) => ({
  apiUrl: "https://socialhub-ai-backend.onrender.com", demoMode: true,
  setApiUrl: (apiUrl) => set({ apiUrl }), setDemoMode: (demoMode) => set({ demoMode }),
}));
