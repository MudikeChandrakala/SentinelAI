import { useEffect, useRef } from "react";

import { buildWsUrl } from "../lib/constants.js";
import useConnectionStore from "../store/connectionStore.js";

const WS_URL = buildWsUrl();
const RECONNECT_DELAY_MS = 3000;

/**
 * Establishes and maintains the single shared WebSocket connection to
 * `/ws/live`, updating connection status in the Zustand store and
 * auto-reconnecting on drop. Call once, at the layout level.
 */
function useLiveSocket() {
  const setConnected = useConnectionStore((state) => state.setConnected);
  const setLastMessage = useConnectionStore((state) => state.setLastMessage);
  const socketRef = useRef(null);
  const reconnectTimerRef = useRef(null);

  useEffect(() => {
    let isUnmounted = false;

    const connect = () => {
      const socket = new WebSocket(WS_URL);
      socketRef.current = socket;

      socket.onopen = () => {
        setConnected(true);
      };

      socket.onmessage = (event) => {
        try {
          setLastMessage(JSON.parse(event.data));
        } catch {
          setLastMessage(event.data);
        }
      };

      socket.onclose = () => {
        setConnected(false);
        if (!isUnmounted) {
          reconnectTimerRef.current = setTimeout(connect, RECONNECT_DELAY_MS);
        }
      };

      socket.onerror = () => {
        socket.close();
      };
    };

    connect();

    return () => {
      isUnmounted = true;
      clearTimeout(reconnectTimerRef.current);
      socketRef.current?.close();
    };
  }, [setConnected, setLastMessage]);

  return socketRef;
}

export default useLiveSocket;
