import { useEffect } from "react";

import useAppStore from "../store/appStore.js";
import useConnectionStore from "../store/connectionStore.js";

/**
 * Watches the shared WebSocket's last message and merges any
 * `simulation_tick` payload into the domain store. Separated from
 * `useLiveSocket` so the transport and the data-merging policy can evolve
 * independently.
 */
function useLiveSync() {
  const lastMessage = useConnectionStore((state) => state.lastMessage);
  const applyTick = useAppStore((state) => state.applyTick);

  useEffect(() => {
    if (!lastMessage || typeof lastMessage !== "object") return;
    if (lastMessage.type === "simulation_tick") {
      applyTick(lastMessage);
    }
  }, [lastMessage, applyTick]);
}

export default useLiveSync;
