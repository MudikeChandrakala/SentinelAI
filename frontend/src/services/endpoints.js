import apiClient from "./apiClient.js";

/**
 * Thin wrapper functions around each backend router. Paths include the
 * trailing slash to match the routers exactly
 * (e.g. `APIRouter(prefix="/api/dashboard")` + `@router.get("/")`).
 */
export const fetchDashboard = () => apiClient.get("/dashboard/");
export const fetchZones = () => apiClient.get("/zones/");
export const fetchSensors = () => apiClient.get("/sensors/");
export const fetchAlerts = () => apiClient.get("/alerts/");
export const fetchIncidents = () => apiClient.get("/incidents/");
