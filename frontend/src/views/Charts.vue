<template>
  <div>
    <h3>数据统计</h3>
    <!-- 概览卡片 -->
    <el-row :gutter="20">
      <el-col :span="4" v-for="card in cards" :key="card.label">
        <el-card shadow="hover" :body-style="{ padding: '20px', textAlign: 'center' }">
          <div style="font-size: 24px; color: #409EFF;">{{ card.value }}</div>
          <div style="margin-top: 10px;">{{ card.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>图书分类分布</template>
          <div ref="pieChart" style="width: 100%; height: 300px;"></div>
          <!-- 表格展示分类数据，有数据时显示表格，无数据时显示空状态 -->
          <el-table :data="categoryTableData" border style="margin-top: 20px;" v-if="categoryTableData.length">
            <el-table-column prop="name" label="分类名称" />
            <el-table-column prop="value" label="图书数量" />
          </el-table>
          <el-empty v-else description="暂无分类数据" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>近12个月借阅趋势</template>
          <div ref="barChart" style="width: 100%; height: 400px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import axios from 'axios'
import * as echarts from 'echarts'

const cards = ref([
  { label: '图书总数', value: 0 },
  { label: '在借数量', value: 0 },
  { label: '逾期中', value: 0 },
  { label: '用户总数', value: 0 },
  { label: '未缴罚金', value: '0.00' },
])

let pieChart = null
let barChart = null
const pieChartRef = ref(null)
const barChartRef = ref(null)
const categoryTableData = ref([])

const loadOverview = async () => {
  const res = await axios.get('/api/stats/overview')
  if (res.data.code === 200) {
    const d = res.data.data
    cards.value[0].value = d.total_books
    cards.value[1].value = d.borrowed_count
    cards.value[2].value = d.overdue_count
    cards.value[3].value = d.total_users
    cards.value[4].value = d.total_fines.toFixed(2)
  }
}

const initPieChart = async () => {
  const res = await axios.get('/api/stats/category_pie')
  if (res.data.code !== 200) return
  const data = res.data.data
  // 更新表格数据（必须在 setOption 之前确保数据已赋值）
  categoryTableData.value = data
  if (pieChart) {
    pieChart.setOption({
      tooltip: { trigger: 'item' },
      legend: { orient: 'vertical', left: 'left' },
      series: [{
        name: '图书分类',
        type: 'pie',
        radius: ['40%', '70%'],
        data: data,
        emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.5)' } }
      }]
    })
  }
}

const initBarChart = async () => {
  const res = await axios.get('/api/stats/borrow_trend')
  if (res.data.code !== 200) return
  const data = res.data.data
  if (barChart) {
    barChart.setOption({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: data.map(item => item.month) },
      yAxis: { type: 'value', name: '借阅量' },
      series: [{ data: data.map(item => item.count), type: 'bar', itemStyle: { color: '#409EFF' } }]
    })
  }
}

const handleResize = () => {
  pieChart?.resize()
  barChart?.resize()
}

onMounted(() => {
  loadOverview()
  if (pieChartRef.value) {
    pieChart = echarts.init(pieChartRef.value)
    initPieChart()
  }
  if (barChartRef.value) {
    barChart = echarts.init(barChartRef.value)
    initBarChart()
  }
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  pieChart?.dispose()
  barChart?.dispose()
})
</script>