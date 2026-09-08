<template>
  <div class="chart-container">
    <canvas ref="chartCanvas"></canvas>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const props = defineProps({
  data: {
    type: Array,
    required: true
  },
  title: {
    type: String,
    default: 'Évolution Mensuelle du Budget'
  }
})

const chartCanvas = ref(null)
let chartInstance = null

onMounted(() => {
  createChart()
})

watch(() => props.data, () => {
  if (chartInstance) {
    updateChart()
  }
}, { deep: true })

function createChart() {
  if (!chartCanvas.value) return

  const ctx = chartCanvas.value.getContext('2d')

  // Prepare monthly data
  const monthlyData = prepareMonthlyData()

  chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: monthlyData.labels,
      datasets: [
        {
          label: 'Budget Alloué',
          data: monthlyData.budget,
          borderColor: 'rgba(102, 126, 234, 1)',
          backgroundColor: 'rgba(102, 126, 234, 0.1)',
          borderWidth: 3,
          fill: true,
          tension: 0.4,
          pointRadius: 5,
          pointHoverRadius: 7,
          pointBackgroundColor: 'rgba(102, 126, 234, 1)',
          pointBorderColor: '#fff',
          pointBorderWidth: 2
        },
        {
          label: 'Montant Dépensé',
          data: monthlyData.depense,
          borderColor: 'rgba(239, 68, 68, 1)',
          backgroundColor: 'rgba(239, 68, 68, 0.1)',
          borderWidth: 3,
          fill: true,
          tension: 0.4,
          pointRadius: 5,
          pointHoverRadius: 7,
          pointBackgroundColor: 'rgba(239, 68, 68, 1)',
          pointBorderColor: '#fff',
          pointBorderWidth: 2
        },
        {
          label: 'Budget Restant',
          data: monthlyData.restant,
          borderColor: 'rgba(16, 185, 129, 1)',
          backgroundColor: 'rgba(16, 185, 129, 0.1)',
          borderWidth: 3,
          fill: true,
          tension: 0.4,
          pointRadius: 5,
          pointHoverRadius: 7,
          pointBackgroundColor: 'rgba(16, 185, 129, 1)',
          pointBorderColor: '#fff',
          pointBorderWidth: 2
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: 'index',
        intersect: false,
      },
      plugins: {
        legend: {
          position: 'top',
          labels: {
            usePointStyle: true,
            padding: 15,
            font: {
              size: 13,
              weight: '600'
            }
          }
        },
        title: {
          display: true,
          text: props.title,
          font: {
            size: 16,
            weight: 'bold'
          },
          padding: {
            top: 10,
            bottom: 20
          }
        },
        tooltip: {
          backgroundColor: 'rgba(0, 0, 0, 0.8)',
          padding: 12,
          titleFont: {
            size: 14,
            weight: 'bold'
          },
          bodyFont: {
            size: 13
          },
          callbacks: {
            label: function(context) {
              // Tooltip Currency Formatting
              let label = context.dataset.label || ''
              if (label) {
                label += ': '
              }
              label += new Intl.NumberFormat('fr-MG', {
                style: 'currency',
                currency: 'MGA',
                minimumFractionDigits: 0
              }).format(context.parsed.y).replace('MGA', 'Ar')
              return label
            }
          }
        }
      },
      scales: {
        x: {
          grid: {
            display: false
          },
          ticks: {
            font: {
              size: 12,
              weight: '600'
            }
          }
        },
        y: {
          beginAtZero: true,
          grid: {
            color: 'rgba(0, 0, 0, 0.05)'
          },
          ticks: {
            callback: function(value) {
              // Y-Axis Full Currency Formatting:
              // Displays the complete numeric value with 'Ar' suffix.
              return new Intl.NumberFormat('fr-MG', {
                style: 'currency',
                currency: 'MGA',
                minimumFractionDigits: 0
              }).format(value).replace('MGA', 'Ar')
            },
            font: {
              size: 11
            }
          }
        }
      }
    }
  })
}

function prepareMonthlyData() {
  // Simulate monthly data based on projects
  // In a real scenario, this would come from an aggregation endpoint
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
  const currentMonth = new Date().getMonth()

  // Take the last 6 months
  const labels = []
  for (let i = 5; i >= 0; i--) {
    const monthIndex = (currentMonth - i + 12) % 12
    labels.push(months[monthIndex])
  }

  // Calculate cumulative totals
  const totalBudget = props.data.reduce((sum, p) => sum + (p.budget || 0), 0)
  const totalDepense = props.data.reduce((sum, p) => sum + (p.ecart || 0), 0)
  const totalRestant = props.data.reduce((sum, p) => sum + (p.reel || 0), 0)

  // Simulate a 6-month progression
  const budget = []
  const depense = []
  const restant = []

  for (let i = 0; i < 6; i++) {
    const ratio = (i + 1) / 6
    budget.push(Math.round(totalBudget * ratio))
    depense.push(Math.round(totalDepense * ratio * (0.8 + Math.random() * 0.4)))
    restant.push(Math.round(totalRestant * (1.2 - ratio)))
  }

  return { labels, budget, depense, restant }
}

function updateChart() {
  if (!chartInstance) return

  const monthlyData = prepareMonthlyData()

  chartInstance.data.labels = monthlyData.labels
  chartInstance.data.datasets[0].data = monthlyData.budget
  chartInstance.data.datasets[1].data = monthlyData.depense
  chartInstance.data.datasets[2].data = monthlyData.restant
  chartInstance.update()
}
</script>

<style scoped>
.chart-container {
  position: relative;
  height: 400px;
  width: 100%;
}
</style>
