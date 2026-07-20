import { create } from "zustand";

/**
 * Tracks the live WebSocket connection status and the most recent inbound
 * message, so any component can react without prop drilling.
 */
const useConnectionStore = create((set) => ({
  isConnected: false,
  lastMessage: null,

  setConnected: (isConnected) => set({ isConnected }),
  setLastMessage: (lastMessage) => set({ lastMessage }),
}));

export default useConnectionStore;
