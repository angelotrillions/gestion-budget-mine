import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import { dashboardAPI } from '@/api/dashboard';

export const useNotificationStore = defineStore('notifications', () => {
  // State
  const isOpen = ref(false);
  const detailedRessources = ref([]);
  const pendingDemandesCount = ref(0);
  const projectAlerts = ref([]); // Store project-level alerts from backend

  // Actions
  function toggle() {
    isOpen.value = !isOpen.value;
  }

  function close() {
    isOpen.value = false;
  }

  async function fetchNotifications() {
    try {
      const [ressourcesRes, alertsRes] = await Promise.all([
        dashboardAPI.getRessources(),
        dashboardAPI.getAlerts(),
      ]);

      // Detailed resources enrichment is usually handled in Dashboard.vue
      // But we update the pending count here
      pendingDemandesCount.value = alertsRes.data.demandes_en_attente || 0;
      projectAlerts.value = (alertsRes.data.alertes || []).filter(a => a.type === 'DEPASSEMENT' || a.type === 'CRITIQUE');

    } catch (error) {
      console.error('Error fetching notifications:', error);
    }
  }

  function updateRessources(ressources) {
    detailedRessources.value = ressources;
  }
  
  function updatePendingDemandesCount(count) {
    pendingDemandesCount.value = count;
  }

  function updateProjectAlerts(alerts) {
    projectAlerts.value = alerts;
  }

  // Getters
  const budgetOverrunAlerts = computed(() => {
    // Combine resource-level overruns and project-level overruns
    const resourceOverruns = detailedRessources.value
      .filter(ress => ress.is_overrun)
      .map(ress => ({
        id: `overrun-ress-${ress.id}`,
        ressourceId: ress.id,
        type: 'overrun',
        message: `Budget dépassé pour ${ress.designation}`,
        color: 'danger'
      }));

    const formattedProjectAlerts = projectAlerts.value.map(a => ({
        id: `overrun-proj-${a.id}`,
        projectId: a.id,
        type: 'overrun',
        message: a.message,
        color: a.couleur === 'rouge' ? 'danger' : 'warning'
    }));

    return [...formattedProjectAlerts, ...resourceOverruns];
  });

  const pendingRequestsAlerts = computed(() => {
    if (pendingDemandesCount.value > 0) {
      return [{
        id: 'pending-requests',
        type: 'pending',
        count: pendingDemandesCount.value,
        message: `${pendingDemandesCount.value} demande(s) en attente de validation`,
        color: 'warning'
      }];
    }
    return [];
  });
  
  const allAlerts = computed(() => {
    return [...pendingRequestsAlerts.value, ...budgetOverrunAlerts.value];
  });

  const totalAlertsCount = computed(() => {
    // Return the absolute total of all individual alerts (Pending group + individual overruns)
    return allAlerts.value.length;
  });

  return { 
    isOpen, 
    toggle, 
    close,
    fetchNotifications, 
    updateRessources,
    updatePendingDemandesCount,
    updateProjectAlerts,
    allAlerts,
    totalAlertsCount,
    budgetOverrunAlerts,
    pendingRequestsAlerts
  };
});
