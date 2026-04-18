import { useState, useEffect } from 'react'
import { 
  Container, Grid, Card, CardContent, Typography, Box, 
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
  Button, Chip, IconButton, TextField, InputAdornment, Paper,
  Alert, CircularProgress
} from '@mui/material'
import { 
  CloudUpload, Warning, CheckCircle, Search, Refresh 
} from '@mui/icons-material'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface DashboardFile {
  id: string
  file_name: string
  upload_date: string
  total_debit: number
  total_credit: number
  status: string
  has_exceptions: boolean
  is_iat: boolean
  company_name?: string
}

export default function Dashboard() {
  const [files, setFiles] = useState<DashboardFile[]>([])
  const [loading, setLoading] = useState(true)
  const [uploadFile, setUploadFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')

  const fetchFiles = async () => {
    setLoading(true)
    try {
      const response = await axios.get(`${API_URL}/api/v1/files/`)
      setFiles(response.data)
    } catch (error) {
      console.error('Error fetching files:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchFiles()
  }, [])

  const handleFileUpload = async () => {
    if (!uploadFile) return
    
    setUploading(true)
    const formData = new FormData()
    formData.append('file', uploadFile)
    
    try {
      await axios.post(`${API_URL}/api/v1/files/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      setUploadFile(null)
      fetchFiles()
    } catch (error) {
      console.error('Error uploading file:', error)
    } finally {
      setUploading(false)
    }
  }

  const filteredFiles = files.filter(f => 
    f.file_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    f.company_name?.toLowerCase().includes(searchTerm.toLowerCase())
  )

  const totalDebit = files.reduce((sum, f) => sum + f.total_debit, 0)
  const totalCredit = files.reduce((sum, f) => sum + f.total_credit, 0)
  const filesWithExceptions = files.filter(f => f.has_exceptions).length

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
      <Typography variant="h4" component="h1" gutterBottom sx={{ mb: 4 }}>
        لوحة معلومات ACH
      </Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={3}>
          <Card sx={{ bgcolor: '#e3f2fd' }}>
            <CardContent>
              <Typography color="text.secondary">إجمالي المدين</Typography>
              <Typography variant="h4">
                {totalDebit.toLocaleString('en-US', { style: 'currency', currency: 'USD' })}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card sx={{ bgcolor: '#e8f5e9' }}>
            <CardContent>
              <Typography color="text.secondary">إجمالي الدائن</Typography>
              <Typography variant="h4">
                {totalCredit.toLocaleString('en-US', { style: 'currency', currency: 'USD' })}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="text.secondary">عدد الملفات</Typography>
              <Typography variant="h4">{files.length}</Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={3}>
          <Card sx={{ bgcolor: filesWithExceptions > 0 ? '#ffebee' : '#f5f5f5' }}>
            <CardContent>
              <Typography color="text.secondary">ملفات فيها أخطاء</Typography>
              <Typography variant="h4" color={filesWithExceptions > 0 ? 'error' : 'inherit'}>
                {filesWithExceptions}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Card sx={{ mb: 4, p: 2 }}>
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center', flexWrap: 'wrap' }}>
          <Button
            variant="contained"
            startIcon={<CloudUpload />}
            onClick={() => document.getElementById('file-input')?.click()}
          >
            رفع ملف ACH
          </Button>
          <input
            id="file-input"
            type="file"
            hidden
            accept=".txt"
            onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
          />
          {uploadFile && (
            <>
              <Typography>{uploadFile.name}</Typography>
              <Button 
                variant="contained" 
                color="success"
                onClick={handleFileUpload}
                disabled={uploading}
              >
                {uploading ? 'جاري الرفع...' : 'تأكيد'}
              </Button>
            </>
          )}
          <Box sx={{ flexGrow: 1 }} />
          <TextField
            size="small"
            placeholder="بحث..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            InputProps={{
              startAdornment: (
                <InputAdornment position="start">
                  <Search />
                </InputAdornment>
              ),
            }}
          />
          <IconButton onClick={fetchFiles}>
            <Refresh />
          </IconButton>
        </Box>
      </Card>

      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            أحدث الملفات
          </Typography>
          {loading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
              <CircularProgress />
            </Box>
          ) : (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>اسم الملف</TableCell>
                    <TableCell>الشركة</TableCell>
                    <TableCell>تاريخ الرفع</TableCell>
                    <TableCell align="left">المدين</TableCell>
                    <TableCell align="left">الدائن</TableCell>
                    <TableCell>الحالة</TableCell>
                    <TableCell>الأخطاء</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {filteredFiles.map((file) => (
                    <TableRow key={file.id} hover>
                      <TableCell>{file.file_name}</TableCell>
                      <TableCell>{file.company_name || '-'}</TableCell>
                      <TableCell>
                        {new Date(file.upload_date).toLocaleDateString('ar-SA')}
                      </TableCell>
                      <TableCell align="left">
                        {file.total_debit.toLocaleString('en-US', { style: 'currency', currency: 'USD' })}
                      </TableCell>
                      <TableCell align="left">
                        {file.total_credit.toLocaleString('en-US', { style: 'currency', currency: 'USD' })}
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={file.status === 'completed' ? 'مكتمل' : 'قيد المعالجة'} 
                          color={file.status === 'completed' ? 'success' : 'warning'}
                          size="small"
                        />
                      </TableCell>
                      <TableCell>
                        {file.has_exceptions ? (
                          <Chip icon={<Warning />} label="يوجد أخطاء" color="error" size="small" />
                        ) : (
                          <Chip icon={<CheckCircle />} label="سليم" color="success" size="small" />
                        )}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </CardContent>
      </Card>
    </Container>
  )
}