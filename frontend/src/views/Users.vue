<template>
  <div>
    <h3>用户管理</h3>
    <el-table :data="userList" border>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="real_name" label="真实姓名" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="email" label="邮箱" />
      <el-table-column prop="role" label="角色" width="80" />
      <el-table-column prop="status" label="状态" width="80">
        <template #default="scope">
          <el-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
            {{ scope.row.status === 1 ? '正常' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="max_borrow_count" label="最大借阅数" width="100" />
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <el-button size="small" type="warning" @click="openEditDialog(scope.row)"
            :disabled="scope.row.id === currentUserId">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteUser(scope.row.id)"
            :disabled="scope.row.id === currentUserId">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showEditDialog" title="编辑用户">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="真实姓名"><el-input v-model="editForm.real_name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="editForm.phone" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="editForm.email" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="editForm.role">
            <el-option label="管理员" value="admin" />
            <el-option label="普通用户" value="user" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="editForm.status" :active-value="1" :inactive-value="0" />
        </el-form-item>
        <el-form-item label="最大借阅数">
          <el-input-number v-model="editForm.max_borrow_count" :min="1" :max="20" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="updateUser">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const currentUserId = computed(() => userStore.user?.id)

const userList = ref([])
const showEditDialog = ref(false)
const editForm = ref({
  id: null, real_name: '', phone: '', email: '', role: 'user', status: 1, max_borrow_count: 5
})

const loadUsers = async () => {
  const res = await axios.get('/api/users')
  if (res.data.code === 200) userList.value = res.data.data
}

const openEditDialog = (user) => {
  editForm.value = {
    id: user.id,
    real_name: user.real_name || '',
    phone: user.phone || '',
    email: user.email || '',
    role: user.role,
    status: user.status,
    max_borrow_count: user.max_borrow_count
  }
  showEditDialog.value = true
}

const updateUser = async () => {
  const res = await axios.put(`/api/users/${editForm.value.id}`, {
    real_name: editForm.value.real_name,
    phone: editForm.value.phone,
    email: editForm.value.email,
    role: editForm.value.role,
    status: editForm.value.status,
    max_borrow_count: editForm.value.max_borrow_count
  })
  if (res.data.code === 200) {
    ElMessage.success('用户信息已更新')
    showEditDialog.value = false
    loadUsers()
  } else {
    ElMessage.error(res.data.message)
  }
}

const deleteUser = (userId) => {
  ElMessageBox.confirm('确定要删除该用户吗？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    const res = await axios.delete(`/api/users/${userId}`)
    if (res.data.code === 200) {
      ElMessage.success('删除成功')
      loadUsers()
    } else {
      ElMessage.error(res.data.message)
    }
  }).catch(() => {})
}

onMounted(loadUsers)
</script>