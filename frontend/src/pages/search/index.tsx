import { useState } from 'react'
import Layout from '../../components/Layout'
import { 
  Container, Typography, TextField, Grid, Paper, Table, 
  TableBody, TableCell, TableContainer, TableHead, TableRow, Box
} from '@mui/material'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function SearchPage() {
  const [searchType, setSearchType] = useState<'transactions' | 'files'>('transactions')
  const [searchParams, setSearchParams] = useState({
    individual_name: '',
    amount_min: '',
    amount_max: '',
    file_name: '',
    status: ''
  })
  const [results, setResults] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const handleSearch = async () => {
    setLoading(true)
    try {
      if (searchType === 'transactions') {
        const params: any = {}
        if (searchParams.individual_name) params.individual_name = searchParams.individual_name
        if (searchParams.amount_min) params.amount_min = parseFloat(searchParams.amount_min)
        if (searchParams.amount_max) params.amount_max = parseFloat(searchParams.amount_max)
        
        const response = await axios.get(`${API_URL}/api/v1/search/transactions`, { params })
        setResults(response.data)
      } else {
        const params: any = {}
        if (searchParams.file_name) params.file_name = searchParams.file_name
        if (searchParams.status) params.status = searchParams.status
        
        const response = await axios.get(`${API_URL}/api/v1/search/files`, { params })
        setResults(response.data)
      }
    } catch (error) {
      console.error('Error searching:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <Container maxWidth="xl">
        <Typography variant="h5" gutterBottom>البحث والتدقيق</Typography>
        
        <Paper sx={{ p: 3, mb: 3 }}>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={3}>
              <TextField
                select
                fullWidth
                label="نوع البحث"
                value={searchType}
                onChange={(e) => { setSearchType(e.target.value as any); setResults(null) }}
              >
                <option value="transactions">معاملات</option>
                <option value="files">ملفات</option>
              </TextField>
            </Grid>
            
            {searchType === 'transactions' && (
              <>
                <Grid item xs={12} md={3}>
                  <TextField fullWidth label="اسم العميل" 
                    value={searchParams.individual_name}
                    onChange={(e) => setSearchParams({...searchParams, individual_name: e.target.value})} />
                </Grid>
                <Grid item xs={6} md={2}>
                  <TextField fullWidth label="الحد الأدنى للمبلغ" type="number"
                    value={searchParams.amount_min}
                    onChange={(e) => setSearchParams({...searchParams, amount_min: e.target.value})} />
                </Grid>
                <Grid item xs={6} md={2}>
                  <TextField fullWidth label="الحد الأعلى للمبلغ" type="number"
                    value={searchParams.amount_max}
                    onChange={(e) => setSearchParams({...searchParams, amount_max: e.target.value})} />
                </Grid>
              </>
            )}
            
            {searchType === 'files' && (
              <>
                <Grid item xs={12} md={3}>
                  <TextField fullWidth label="اسم الملف"
                    value={searchParams.file_name}
                    onChange={(e) => setSearchParams({...searchParams, file_name: e.target.value})} />
                </Grid>
                <Grid item xs={12} md={3}>
                  <TextField fullWidth label="الحالة" 
                    value={searchParams.status}
                    onChange={(e) => setSearchParams({...searchParams, status: e.target.value})} />
                </Grid>
              </>
            )}
            
            <Grid item xs={12} md={2}>
              <Box sx={{ display: 'flex', gap: 1 }}>
                <TextField 
                  fullWidth 
                  label="بحث" 
                  onClick={handleSearch}
                  InputProps={{ readOnly: true }}
                  sx={{ cursor: 'pointer', bgcolor: 'primary.main', color: 'white', '&:hover': { bgcolor: 'primary.dark' } }}
                />
              </Box>
            </Grid>
          </Grid>
        </Paper>
        
        {loading && <Typography>جاري البحث...</Typography>}
        
        {results && (
          <Paper sx={{ p: 2 }}>
            {searchType === 'transactions' ? (
              <>
                <Typography>عدد النتائج: {results.total}</Typography>
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>اسم العميل</TableCell>
                        <TableCell>رقم الحساب</TableCell>
                        <TableCell>المبلغ</TableCell>
                        <TableCell>اسم الملف</TableCell>
                        <TableCell>الشركة</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {results.transactions?.map((t: any) => (
                        <TableRow key={t.id}>
                          <TableCell>{t.individual_name}</TableCell>
                          <TableCell>{t.dfi_account_number}</TableCell>
                          <TableCell>${t.amount?.toLocaleString()}</TableCell>
                          <TableCell>{t.file_name}</TableCell>
                          <TableCell>{t.company_name}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </>
            ) : (
              <>
                <Typography>عدد النتائج: {results.total}</Typography>
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>اسم الملف</TableCell>
                        <TableCell>التاريخ</TableCell>
                        <TableCell>المدين</TableCell>
                        <TableCell>الدائن</TableCell>
                        <TableCell>الحالة</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {results.files?.map((f: any) => (
                        <TableRow key={f.id}>
                          <TableCell>{f.file_name}</TableCell>
                          <TableCell>{new Date(f.upload_date).toLocaleDateString('ar-SA')}</TableCell>
                          <TableCell>${f.total_debit?.toLocaleString()}</TableCell>
                          <TableCell>${f.total_credit?.toLocaleString()}</TableCell>
                          <TableCell>{f.status}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </>
            )}
          </Paper>
        )}
      </Container>
    </Layout>
  )
}