<template>
  <div class="chart-container">
    <canvas ref="chartCanvas" :width="chartWidth"></canvas>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const props = defineProps({
  data: {
    type: Array,
    required: true
  },
  options: {
    type: Object,
    default: () => ({})
  }
})

const chartCanvas = ref(null)
let chartInstance = null

const chartWidth = computed(() => {
  const minWidthPerProject = 70; // Minimum width for each project (group of 3 bars)
  const numberOfProjects = props.data.length;
  const calculatedWidth = numberOfProjects * minWidthPerProject;
  // Ensure a minimum chart width, e.g., 600px, or dynamically grow
  return Math.max(calculatedWidth, 600); // 600px is an example, adjust as needed
});

onMounted(() => {
  createChart()
})

watch(() => [props.data, props.options], () => {
  if (chartInstance) {
    updateChart()
  }
}, { deep: true })

function createChart() {
  if (!chartCanvas.value) return

  const ctx = chartCanvas.value.getContext('2d')

  // Prepare data
  const labels = props.data.map(p => p.nom)
  const budgetData = props.data.map(p => {
    const val = Number(p.budget || 0);
    return val > Number.MAX_SAFE_INTEGER ? Number.MAX_SAFE_INTEGER : val;
  })
  const depenseData = props.data.map(p => {
    const val = Number(p.ecart || 0);
    return val > Number.MAX_SAFE_INTEGER ? Number.MAX_SAFE_INTEGER : val;
  })
  const restantData = props.data.map(p => {
    const val = Number(p.reel || 0);
    return val > Number.MAX_SAFE_INTEGER ? Number.MAX_SAFE_INTEGER : val;
  })

  const defaultOptions = getDefaultOptions();
  const finalOptions = {
    ...defaultOptions,
    ...props.options,
    plugins: {
      ...defaultOptions.plugins,
      ...(props.options.plugins || {})
    },
    scales: {
      x: {
        ...defaultOptions.scales.x,
        ...(props.options.scales?.x || {})
      },
      y: {
        ...defaultOptions.scales.y,
        ...(props.options.scales?.y || {})
      }
    }
  };

  chartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Budget Alloué',
          data: budgetData,
          backgroundColor: 'rgba(102, 126, 234, 0.7)', // Slightly more opaque for better visibility
          borderColor: 'rgba(102, 126, 234, 1)',
          borderWidth: 2
        },
        {
          label: 'Montant Dépensé',
          data: depenseData,
          backgroundColor: 'rgba(239, 68, 68, 0.7)',
          borderColor: 'rgba(239, 68, 68, 1)',
          borderWidth: 2
        },
        {
          label: 'Budget Restant',
          data: restantData,
          backgroundColor: 'rgba(16, 185, 129, 0.7)',
          borderColor: 'rgba(16, 185, 129, 1)',
          borderWidth: 2
        }
      ]
    },
    options: finalOptions
  })
}

function updateChart() {
  if (!chartInstance) return

  const labels = props.data.map(p => p.nom)
  const budgetData = props.data.map(p => {
    const val = Number(p.budget || 0);
    return val > Number.MAX_SAFE_INTEGER ? Number.MAX_SAFE_INTEGER : val;
  })
  const depenseData = props.data.map(p => {
    const val = Number(p.ecart || 0);
    return val > Number.MAX_SAFE_INTEGER ? Number.MAX_SAFE_INTEGER : val;
  })
  const restantData = props.data.map(p => {
    const val = Number(p.reel || 0);
    return val > Number.MAX_SAFE_INTEGER ? Number.MAX_SAFE_INTEGER : val;
  })

  chartInstance.data.labels = labels
  chartInstance.data.datasets[0].data = budgetData
  chartInstance.data.datasets[1].data = depenseData
  chartInstance.data.datasets[2].data = restantData
  
  const defaultOptions = getDefaultOptions();
  chartInstance.options = {
    ...defaultOptions,
    ...props.options,
    plugins: {
      ...defaultOptions.plugins,
      ...(props.options.plugins || {})
    },
    scales: {
      x: {
        ...defaultOptions.scales.x,
        ...(props.options.scales?.x || {})
      },
      y: {
        ...defaultOptions.scales.y,
        ...(props.options.scales?.y || {})
      }
    }
  };
  chartInstance.update()
}

function getDefaultOptions() {
  return {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top',
        },
        title: {
          display: true,
          text: 'Comparaison Budget par Projet'
        }
      },
      scales: {
        x: {
          ticks: {
            maxRotation: 45,
            minRotation: 45,
            autoSkip: false
          }
        },
        y: {
          beginAtZero: true,
          ticks: {
            callback: function(value) {
              // Y-Axis Full Currency Formatting:
              // Displays the complete numeric value with 'Ar' suffix.
              // This ensures financial values are shown in full without abbreviations.
              return new Intl.NumberFormat('fr-MG', {
                style: 'currency',
                currency: 'MGA',
                minimumFractionDigits: 0
              }).format(value).replace('MGA', 'Ar')
            }
          }
        }
      }
    };
}

</script>

<style scoped>
.chart-container {
  position: relative;
  height: 400px;
  width: 100%;
  overflow-x: auto; /* Enable horizontal scrolling */
}
</style>
