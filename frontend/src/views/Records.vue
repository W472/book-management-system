<template>
  <div>
    <h3>借阅记录</h3>
    <el-table :data="records" border>
      <el-table-column prop="book_title" label="书名" />
      <el-table-column prop="user_name" label="借阅人" />
      <el-table-column prop="borrow_date" label="借阅日期" />
      <el-table-column prop="due_date" label="应还日期" />
      <el-table-column label="状态">
        <template #default="scope">
          <el-tag v-if="scope.row.status === 'borrowed'"
            :type="isOverdue(scope.row) ? 'danger' : 'warning'">
            {{ isOverdue(scope.row) ? '已逾期' : '借阅中' }}
          </el-tag>
          <el-tag v-else type="success">已归还</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="fine" label="罚金" />
      <el-table-column label="罚金缴纳">
        <template #default="scope">
          <span v-if="scope.row.fine > 0">
            {{ scope.row.fine_paid ? '已缴纳' : '未缴纳' }}
          </span>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column label="操作">
        <template #default="scope">
          <el-button
            v-if="scope.row.status === 'borrowed'"
            size="small" type="danger" @click="returnBook(scope.row.id)">
            归还
          </el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const records = ref([])

const loadRecords = async () => {
  const res = await axios.get('/api/records')
  if (res.data.code === 200) records.value = res.data.data
}

const isOverdue = (row) => {
  if (row.status !== 'borrowed' || !row.due_date) return false
  return new Date(row.due_date) < new Date()
}

const returnBook = async (recordId) => {
  const res = await axios.put(`/api/return/${recordId}`)
  if (res.data.code === 200) {
    ElMessage.success('归还成功，罚金：' + (res.data.fine || 0) + ' 元')
    loadRecords()
  } else {
    ElMessage.error(res.data.message)
  }
}

onMounted(loadRecords)
</script>