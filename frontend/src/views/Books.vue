<template>
  <div>
    <el-form :inline="true">
      <el-form-item>
        <el-input v-model="keyword" placeholder="搜索书名/作者" clearable />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="search">搜索</el-button>
        <el-button @click="showAddDialog = true">添加图书</el-button>
        <el-button type="success" @click="exportExcel" v-if="isAdmin">导出 Excel</el-button>
        <el-button type="warning" @click="triggerImport" v-if="isAdmin">导入 Excel</el-button>
        <input ref="fileInput" type="file" accept=".xlsx,.xls" style="display: none" @change="handleFileImport" />
      </el-form-item>
    </el-form>

    <el-table :data="bookList" border>
      <el-table-column prop="title" label="书名" />
      <el-table-column prop="author" label="作者" />
      <el-table-column prop="isbn" label="ISBN" />
      <el-table-column prop="category" label="分类" />
      <el-table-column prop="available_count" label="可借册数" />
      <el-table-column label="操作">
        <template #default="scope">
          <el-button size="small" @click="borrowBook(scope.row.id)" :disabled="scope.row.available_count===0">借阅</el-button>
          <el-button size="small" type="warning" @click="openEditDialog(scope.row)" v-if="isAdmin">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteBook(scope.row.id)" v-if="isAdmin">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="page"
      :page-size="size"
      :total="total"
      layout="prev, pager, next"
      @current-change="loadBooks"
    />

    <!-- 添加对话框 -->
    <el-dialog v-model="showAddDialog" title="添加图书">
      <el-form :model="addForm" label-width="80px">
        <el-form-item label="书名"><el-input v-model="addForm.title" /></el-form-item>
        <el-form-item label="作者"><el-input v-model="addForm.author" /></el-form-item>
        <el-form-item label="ISBN"><el-input v-model="addForm.isbn" /></el-form-item>
        <el-form-item label="分类"><el-input v-model="addForm.category" /></el-form-item>
        <el-form-item label="数量"><el-input-number v-model="addForm.total_count" :min="1" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="addBook">确定</el-button>
      </template>
    </el-dialog>

    <!-- 编辑对话框 -->
    <el-dialog v-model="showEditDialog" title="编辑图书">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="书名"><el-input v-model="editForm.title" /></el-form-item>
        <el-form-item label="作者"><el-input v-model="editForm.author" /></el-form-item>
        <el-form-item label="ISBN"><el-input v-model="editForm.isbn" /></el-form-item>
        <el-form-item label="分类"><el-input v-model="editForm.category" /></el-form-item>
        <el-form-item label="总册数"><el-input-number v-model="editForm.total_count" :min="1" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="updateBook">保存</el-button>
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
const isAdmin = computed(() => userStore.user?.role === 'admin')

const bookList = ref([])
const page = ref(1)
const size = ref(10)
const total = ref(0)
const keyword = ref('')
const showAddDialog = ref(false)
const addForm = ref({ title: '', author: '', isbn: '', category: '', total_count: 1 })
const showEditDialog = ref(false)
const editForm = ref({ id: null, title: '', author: '', isbn: '', category: '', total_count: 1 })
const fileInput = ref(null)

const loadBooks = async () => {
  const res = await axios.get('/api/books', { params: { page: page.value, size: size.value, keyword: keyword.value } })
  if (res.data.code === 200) {
    bookList.value = res.data.data.list
    total.value = res.data.data.total
  }
}

const search = () => {
  page.value = 1
  loadBooks()
}

const borrowBook = async (bookId) => {
  const res = await axios.post('/api/borrow', { book_id: bookId })
  if (res.data.code === 200) {
    ElMessage.success('借阅成功')
    loadBooks()
  } else {
    ElMessage.error(res.data.message)
  }
}

const addBook = async () => {
  const res = await axios.post('/api/books', addForm.value)
  if (res.data.code === 200) {
    ElMessage.success('添加成功')
    showAddDialog.value = false
    addForm.value = { title: '', author: '', isbn: '', category: '', total_count: 1 }
    loadBooks()
  } else {
    ElMessage.error(res.data.message)
  }
}

const openEditDialog = (book) => {
  editForm.value = {
    id: book.id,
    title: book.title,
    author: book.author,
    isbn: book.isbn,
    category: book.category,
    total_count: book.total_count
  }
  showEditDialog.value = true
}

const updateBook = async () => {
  const res = await axios.put(`/api/books/${editForm.value.id}`, {
    title: editForm.value.title,
    author: editForm.value.author,
    isbn: editForm.value.isbn,
    category: editForm.value.category,
    total_count: editForm.value.total_count
  })
  if (res.data.code === 200) {
    ElMessage.success('更新成功')
    showEditDialog.value = false
    loadBooks()
  } else {
    ElMessage.error(res.data.message)
  }
}

const deleteBook = (bookId) => {
  ElMessageBox.confirm('确定要删除这本图书吗？', '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    const res = await axios.delete(`/api/books/${bookId}`)
    if (res.data.code === 200) {
      ElMessage.success('删除成功')
      loadBooks()
    } else {
      ElMessage.error(res.data.message)
    }
  }).catch(() => {})
}

// Excel 导出
const exportExcel = async () => {
  try {
    const response = await axios.get('/api/books/export', { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'books.xlsx')
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch {
    ElMessage.error('导出失败')
  }
}

// 触发文件选择
const triggerImport = () => {
  fileInput.value.click()
}

// 处理导入
const handleFileImport = async (event) => {
  const file = event.target.files[0]
  if (!file) return
  const formData = new FormData()
  formData.append('file', file)
  try {
    const res = await axios.post('/api/books/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    if (res.data.code === 200) {
      ElMessage.success(res.data.message)
      loadBooks()
    } else {
      ElMessage.error(res.data.message)
    }
  } catch {
    ElMessage.error('导入失败')
  }
  event.target.value = ''
}

onMounted(loadBooks)
</script>