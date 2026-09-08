<template>
  <div class="chart-container">
    <canvas ref="chartCanvas"></canvas>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const props = defineProps({
  data: {
    type: Array,
    required: true
  },
  title: {
    type: String,
    default: 'Répartition du Budget par Projet'
  }
})

const chartCanvas = ref(null)
let chartInstance = null

const isDataEmpty = computed(() => {
  return !props.data || props.data.length === 0 || props.data.every(p => Number(p.value || 0) === 0)
})

onMounted(() => {
  createChart()
  window.addEventListener('resize', handleResize)
})

watch(() => props.data, () => {
  if (chartInstance) {
    updateChart()
  }
}, { deep: true })

function handleResize() {
  if (chartInstance) {
    const newPosition = window.innerWidth < 768 ? 'bottom' : 'right'
    if (chartInstance.options.plugins.legend.position !== newPosition) {
      chartInstance.options.plugins.legend.position = newPosition
      chartInstance.update()
    }
  }
}

function createChart() {
  if (!chartCanvas.value) return
  const ctx = chartCanvas.value.getContext('2d')
  const legendPosition = window.innerWidth < 768 ? 'bottom' : 'right'
  let labels = []
  let budgetData = []
  let colors = { background: [], border: [] }
  let tooltipEnabled = true
  if (isDataEmpty.value) {
    labels = ['Aucune donnée budgétaire à afficher']
    budgetData = [1]
    colors = { background: ['rgba(200, 200, 200, 0.4)'], border: ['rgba(200, 200, 200, 1)'] }
    tooltipEnabled = false
  } else {
    labels = props.data.map(p => p.nom || 'Sans nom')
    budgetData = props.data.map(p => { const val = Number(p.value || 0); return val > Number.MAX_SAFE_INTEGER ? Number.MAX_SAFE_INTEGER : val })
    colors = generateColors(props.data.length)
  }
  chartInstance = new Chart(ctx, {
    type: 'pie',
    data: {
      labels,
      datasets: [{ data: budgetData, backgroundColor: colors.background, borderColor: colors.border, borderWidth: 2, hoverOffset: isDataEmpty.value ? 0 : 15 }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: legendPosition, labels: { padding: 16, font: { size: 13 } } },
        tooltip: {
          enabled: tooltipEnabled,
          callbacks: {
            label: (context) => {
              const label = context.label || ''
              const value = context.parsed
              const total = context.dataset.data.reduce((sum, val) => sum + val, 0)
              const percentage = total > 0 ? ((value / total) * 100).toFixed(1) : 0
              const formattedValue = new Intl.NumberFormat('fr-MG', { style: 'currency', currency: 'MGA', minimumFractionDigits: 0 }).format(value).replace('MGA', 'Ar')
              return `${label}: ${formattedValue} (${percentage}%)`
            }
          }
        }
      }
    }
  })
}

function generateColors(count) {
  const baseColors = [
    { bg: 'rgba(102, 126, 234, 0.7)', border: 'rgba(102, 126, 234, 1)' },
    { bg: 'rgba(16, 185, 129, 0.7)', border: 'rgba(16, 185, 129, 1)' },
    { bg: 'rgba(239, 68, 68, 0.7)', border: 'rgba(239, 68, 68, 1)' },
    { bg: 'rgba(245, 158, 11, 0.7)', border: 'rgba(245, 158, 11, 1)' },
    { bg: 'rgba(139, 92, 246, 0.7)', border: 'rgba(139, 92, 246, 1)' },
    { bg: 'rgba(236, 72, 153, 0.7)', border: 'rgba(236, 72, 153, 1)' },
    { bg: 'rgba(59, 130, 246, 0.7)', border: 'rgba(59, 130, 246, 1)' },
    { bg: 'rgba(251, 146, 60, 0.7)', border: 'rgba(251, 146, 60, 1)' },
    { bg: 'rgba(168, 85, 247, 0.7)', border: 'rgba(168, 85, 247, 1)' },
    { bg: 'rgba(34, 197, 94, 0.7)', border: 'rgba(34, 197, 94, 1)' },
  ]
  const background = []
  const border = []
  for (let i = 0; i < count; i++) {
    const colorIndex = i % baseColors.length
    background.push(baseColors[colorIndex].bg)
    border.push(baseColors[colorIndex].border)
  }
  return { background, border }
}

function updateChart() {
  if (!chartInstance) return
  let labels = []
  let budgetData = []
  let colors = { background: [], border: [] }
  if (isDataEmpty.value) {
    labels = ['Aucune donnée budgétaire à afficher']
    budgetData = [1]
    colors = { background: ['rgba(200, 200, 200, 0.4)'], border: ['rgba(200, 200, 200, 1)'] }
    chartInstance.options.plugins.tooltip.enabled = false
    chartInstance.data.datasets[0].hoverOffset = 0
  } else {
    labels = props.data.map(p => p.nom || 'Sans nom')
    budgetData = props.data.map(p => { const val = Number(p.value || 0); return val > Number.MAX_SAFE_INTEGER ? Number.MAX_SAFE_INTEGER : val })
    colors = generateColors(props.data.length)
    chartInstance.options.plugins.tooltip.enabled = true
    chartInstance.data.datasets[0].hoverOffset = 15
  }
  chartInstance.data.labels = labels
  chartInstance.data.datasets[0].data = budgetData
  chartInstance.data.datasets[0].backgroundColor = colors.background
  chartInstance.data.datasets[0].borderColor = colors.border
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
