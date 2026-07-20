import { create } from "zustand";

import {
  fetchAlerts,
  fetchDashboard,
  fetchIncidents,
  fetchSensors,
} from "../services/endpoints.js";

function upsertById(list, item) {
  const idx = list.findIndex((existing) => existing.id === item.id);
  if (idx === -1) return [item, ...list];
  const next = [...list];
  next[idx] = { ...next[idx], ...item };
  return next;
}

function upsertByZoneId(list, item) {
  const idx = list.findIndex((existing) => existing.zone_id === item.zone_id);
  if (idx === -1) return [item, ...list];
  const next = [...list];
  next[idx] = item;
  return next;
}

/**
 * Single source of truth for live plant state. Populated on load via REST
 * (`fetch*Data` actions) and kept fresh afterwards by `applyTick`, which
 * merges each `/ws/live` `simulation_tick` payload in place — no page
 * refresh or refetch is ever required.
 */
const useAppStore = create((set, get) => ({
  zones: [],
  sensors: [],
  alerts: [],
  incidents: [],

  overallRisk: 0,
  totalZones: 0,
  activeAlerts: 0,
  activeIncidents: 0,
  lastTickAt: null,

  loading: { dashboard: false, sensors: false, alerts: false, incidents: false },
  errors: { dashboard: null, sensors: null, alerts: null, incidents: null },
  hasLoadedOnce: false,
  _loadingAll: false,

  recomputeAggregates: () => {
    const { zones, alerts, incidents } = get();
    const totalZones = zones.length;
    const overallRisk = totalZones
      ? Math.round((zones.reduce((sum, z) => sum + z.risk_score, 0) / totalZones) * 100) / 100
      : 0;
    const activeAlerts = alerts.filter((a) => a.status === "Active").length;
    const activeIncidents = incidents.filter((i) => i.status === "Open").length;
    set({ overallRisk, totalZones, activeAlerts, activeIncidents });
  },

  fetchDashboardData: async () => {
    set((s) => ({ loading: { ...s.loading, dashboard: true }, errors: { ...s.errors, dashboard: null } }));
    try {
      const { data } = await fetchDashboard();
      set({
        zones: data.zones,
        overallRisk: data.overall_risk,
        totalZones: data.total_zones,
        activeAlerts: data.active_alerts,
        activeIncidents: data.active_incidents,
      });
    } catch (err) {
      set((s) => ({ errors: { ...s.errors, dashboard: err.message } }));
    } finally {
      set((s) => ({ loading: { ...s.loading, dashboard: false } }));
    }
  },

  fetchSensorsData: async () => {
    set((s) => ({ loading: { ...s.loading, sensors: true }, errors: { ...s.errors, sensors: null } }));
    try {
      const { data } = await fetchSensors();
      set({ sensors: data });
    } catch (err) {
      set((s) => ({ errors: { ...s.errors, sensors: err.message } }));
    } finally {
      set((s) => ({ loading: { ...s.loading, sensors: false } }));
    }
  },

  fetchAlertsData: async () => {
    set((s) => ({ loading: { ...s.loading, alerts: true }, errors: { ...s.errors, alerts: null } }));
    try {
      const { data } = await fetchAlerts();
      set({ alerts: data });
      get().recomputeAggregates();
    } catch (err) {
      set((s) => ({ errors: { ...s.errors, alerts: err.message } }));
    } finally {
      set((s) => ({ loading: { ...s.loading, alerts: false } }));
    }
  },

  fetchIncidentsData: async () => {
    set((s) => ({ loading: { ...s.loading, incidents: true }, errors: { ...s.errors, incidents: null } }));
    try {
      const { data } = await fetchIncidents();
      set({ incidents: data });
      get().recomputeAggregates();
    } catch (err) {
      set((s) => ({ errors: { ...s.errors, incidents: err.message } }));
    } finally {
      set((s) => ({ loading: { ...s.loading, incidents: false } }));
    }
  },

  /** Load every REST resource once, in parallel. Safe to call repeatedly. */
  loadAll: async () => {
    if (get()._loadingAll) return;
    set({ _loadingAll: true });
    await Promise.all([
      get().fetchDashboardData(),
      get().fetchSensorsData(),
      get().fetchAlertsData(),
      get().fetchIncidentsData(),
    ]);
    set({ _loadingAll: false, hasLoadedOnce: true });
  },

  /** Merge a `{type: "simulation_tick", zones, readings, alerts, incidents}` WS payload. */
  applyTick: (payload) => {
    set((state) => {
      let zones = state.zones;
      for (const zone of payload.zones || []) {
        zones = upsertById(zones, zone);
      }

      let sensors = state.sensors;
      for (const reading of payload.readings || []) {
        sensors = upsertByZoneId(sensors, reading);
      }
      sensors = [...sensors].sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));

      let alerts = state.alerts;
      for (const alert of payload.alerts || []) {
        if (!alerts.some((existing) => existing.id === alert.id)) {
          alerts = [alert, ...alerts];
        }
      }

      let incidents = state.incidents;
      for (const incident of payload.incidents || []) {
        if (!incidents.some((existing) => existing.id === incident.id)) {
          incidents = [incident, ...incidents];
        }
      }

      return {
        zones,
        sensors,
        alerts,
        incidents,
        lastTickAt: payload.timestamp || new Date().toISOString(),
      };
    });
    get().recomputeAggregates();
  },
}));

export default useAppStore;
