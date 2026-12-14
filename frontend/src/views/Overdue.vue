<template>
  <div>
    <h3>逾期管理</h3>
    <el-tabs v-model="activeTab">
      <el-tab-pane label="当前逾期" name="overdue">
        <el-table :data="overdueList" border>
          <el-table-column prop="user_name" label="借阅人" />
          <el-table-column prop="book_title" label="书名" />
          <el-table-column prop="borrow_date" label="借阅日期" />
          <el-table-column prop="due_date" label="应还日期" />
          <el-table-column prop="overdue_days" label="逾期天数" />
        </el-table>
      </el-tab-pane>
      <el-tab-pane label="未缴罚金" name="unpaid">
        <el-table :data="unpaidList" border>
          <el-table-column prop="user_name" label="借阅人" />
          <el-table-column prop="book_title" label="书名" />
          <el-table-column prop="return_date" label="归还日期" />
          <el-table-column prop="fine" label="罚金(元)" />
          <el-table-column label="操作">
            <template #default="scope">
              <el-button size="small" type="success" @click="markAsPaid(scope.row.id)"
                :disabled="scope.row.paid">
                {{ scope.row.paid ? '已缴纳' : '标记已缴纳' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const activeTab = ref('overdue')
const overdueList = ref([])
const unpaidList = ref([])

const loadData = async () => {
  const res = await axios.get('/api/overdue')
  if (res.data.code === 200) {
    overdueList.value = res.data.data.overdue_borrowing
    unpaidList.value = res.data.data.unpaid_fines
  }
}

const markAsPaid = async (recordId) => {
  const res = await axios.put(`/api/fine/pay/${recordId}`)
  if (res.data.code === 200) {
    ElMessage.success('罚金已标记为已缴纳')
    loadData()
  } else {
    ElMessage.error(res.data.message)
  }
}

onMounted(loadData)
</script>