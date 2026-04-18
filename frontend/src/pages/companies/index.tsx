import { useState, useEffect } from 'react'
import Layout from '../../components/Layout'
import { 
  Container, Typography, Table, TableBody, TableCell, 
  TableContainer, TableHead, TableRow, Button, Box, 
  Paper, Dialog, DialogTitle, DialogContent, TextField,
  Grid, Alert, LinearProgress 
} from '@mui/material'
import { Add, Visibility } from '@mui/icons-material'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface Company {
  id: string
  company_name: string
  company_number?: string
  address?: string
  city?: string
  state?: string
  email?: string
  created_at: string
}

interface CompanyDetails {
  company: Company
  limits: {
    daily_debit_limit: number
    daily_credit_limit: number
    warning_threshold_percentage: number
    current_debit_today: number
    current_credit_today: number
  }
  expected_files: Array<{
    id: string
    file_pattern: string
    frequency: string
    last_expected_date: string
    last_received_date?: string
    status: string
  }>
}

export default function CompaniesPage() {
  const [companies, setCompanies] = useState<Company[]>([])
  const [loading, setLoading] = useState(true)
  const [showAddDialog, setShowAddDialog] = useState(false)
  const [showDetailsDialog, setShowDetailsDialog] = useState(false)
  const [selectedDetails, setSelectedDetails] = useState<CompanyDetails | null>(null)
  const [newCompany, setNewCompany] = useState({
    company_name: '',
    company_number: '',
    address: '',
    city: '',
    state: '',
    zip_code: '',
    email: ''
  })
  const [newLimit, setNewLimit] = useState({
    daily_debit_limit: 0,
    daily_credit_limit: 0,
    warning_threshold_percentage: 80
  })

  const fetchCompanies = async () => {
    setLoading(true)
    try {
      const response = await axios.get(`${API_URL}/api/v1/companies/`)
      setCompanies(response.data)
    } catch (error) {
      console.error('Error fetching companies:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchCompanies()
  }, [])

  const handleAddCompany = async () => {
    try {
      await axios.post(`${API_URL}/api/v1/companies/`, newCompany)
      setShowAddDialog(false)
      setNewCompany({
        company_name: '',
        company_number: '',
        address: '',
        city: '',
        state: '',
        zip_code: '',
        email: ''
      })
      fetchCompanies()
    } catch (error) {
      console.error('Error adding company:', error)
    }
  }

  const handleViewDetails = async (companyId: string) => {
    try {
      const response = await axios.get(`${API_URL}/api/v1/companies/${companyId}`)
      setSelectedDetails(response.data)
      setShowDetailsDialog(true)
    } catch (error) {
      console.error('Error fetching company details:', error)
    }
  }

  const handleUpdateLimits = async () => {
    if (!selectedDetails) return
    try {
      await axios.put(`${API_URL}/api/v1/companies/${selectedDetails.company.id}/limits`, {
        ...newLimit
      })
      setNewLimit({
        daily_debit_limit: 0,
        daily_credit_limit: 0,
        warning_threshold_percentage: 80
      })
      handleViewDetails(selectedDetails.company.id)
    } catch (error) {
      console.error('Error updating limits:', error)
    }
  }

  return (
    <Layout>
      <Container maxWidth="xl">
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
          <Typography variant="h5">الشركات</Typography>
          <Button variant="contained" startIcon={<Add />} onClick={() => setShowAddDialog(true)}>
            إضافة شركة
          </Button>
        </Box>

        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>اسم الشركة</TableCell>
                <TableCell>رقم الشركة</TableCell>
                <TableCell>المدينة</TableCell>
                <TableCell>البريد الإلكتروني</TableCell>
                <TableCell>الإجراءات</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {companies.map((company) => (
                <TableRow key={company.id} hover>
                  <TableCell>{company.company_name}</TableCell>
                  <TableCell>{company.company_number || '-'}</TableCell>
                  <TableCell>{company.city || '-'}</TableCell>
                  <TableCell>{company.email || '-'}</TableCell>
                  <TableCell>
                    <Button startIcon={<Visibility />} onClick={() => handleViewDetails(company.id)}>
                      عرض
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>

        <Dialog open={showAddDialog} onClose={() => setShowAddDialog(false)} maxWidth="sm" fullWidth>
          <DialogTitle>إضافة شركة جديدة</DialogTitle>
          <DialogContent>
            <Grid container spacing={2} sx={{ mt: 1 }}>
              <Grid item xs={12}>
                <TextField fullWidth label="اسم الشركة" value={newCompany.company_name} 
                  onChange={(e) => setNewCompany({...newCompany, company_name: e.target.value})} />
              </Grid>
              <Grid item xs={6}>
                <TextField fullWidth label="رقم الشركة" value={newCompany.company_number}
                  onChange={(e) => setNewCompany({...newCompany, company_number: e.target.value})} />
              </Grid>
              <Grid item xs={6}>
                <TextField fullWidth label="البريد الإلكتروني" value={newCompany.email}
                  onChange={(e) => setNewCompany({...newCompany, email: e.target.value})} />
              </Grid>
              <Grid item xs={12}>
                <TextField fullWidth label="العنوان" value={newCompany.address}
                  onChange={(e) => setNewCompany({...newCompany, address: e.target.value})} />
              </Grid>
              <Grid item xs={4}>
                <TextField fullWidth label="المدينة" value={newCompany.city}
                  onChange={(e) => setNewCompany({...newCompany, city: e.target.value})} />
              </Grid>
              <Grid item xs={4}>
                <TextField fullWidth label="الولاية" value={newCompany.state}
                  onChange={(e) => setNewCompany({...newCompany, state: e.target.value})} />
              </Grid>
              <Grid item xs={4}>
                <TextField fullWidth label="الرمز البريدي" value={newCompany.zip_code}
                  onChange={(e) => setNewCompany({...newCompany, zip_code: e.target.value})} />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setShowAddDialog(false)}>إلغاء</Button>
            <Button onClick={handleAddCompany} variant="contained">إضافة</Button>
          </DialogActions>
        </Dialog>

        <Dialog open={showDetailsDialog} onClose={() => setShowDetailsDialog(false)} maxWidth="md" fullWidth>
          <DialogTitle>تفاصيل الشركة</DialogTitle>
          <DialogContent>
            {selectedDetails && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="h6">{selectedDetails.company.company_name}</Typography>
                <Typography variant="body2" color="text.secondary">
                  {selectedDetails.company.address}, {selectedDetails.company.city}, {selectedDetails.company.state}
                </Typography>
                
                <Typography variant="h6" sx={{ mt: 3 }}>الحدود المالية</Typography>
                <Grid container spacing={2}>
                  <Grid item xs={6}>
                    <TextField fullWidth label="حد المدين اليومي" type="number" 
                      value={newLimit.daily_debit_limit || selectedDetails.limits.daily_debit_limit}
                      onChange={(e) => setNewLimit({...newLimit, daily_debit_limit: parseFloat(e.target.value)})} />
                  </Grid>
                  <Grid item xs={6}>
                    <TextField fullWidth label="حد الدائن اليومي" type="number"
                      value={newLimit.daily_credit_limit || selectedDetails.limits.daily_credit_limit}
                      onChange={(e) => setNewLimit({...newLimit, daily_credit_limit: parseFloat(e.target.value)})} />
                  </Grid>
                </Grid>
                
                <Box sx={{ mt: 2 }}>
                  <Typography>المستخدم اليومي: ${selectedDetails.limits.current_debit_today.toLocaleString()} / ${selectedDetails.limits.daily_debit_limit.toLocaleString()}</Typography>
                  <LinearProgress 
                    variant="determinate" 
                    value={(selectedDetails.limits.current_debit_today / selectedDetails.limits.daily_debit_limit) * 100} 
                    color={selectedDetails.limits.current_debit_today > selectedDetails.limits.daily_debit_limit ? 'error' : 'primary'}
                  />
                </Box>

                <Button onClick={handleUpdateLimits} sx={{ mt: 2 }}>تحديث الحدود</Button>

                <Typography variant="h6" sx={{ mt: 3 }}>الملفات المتوقعة</Typography>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>النمط</TableCell>
                      <TableCell>التكرار</TableCell>
                      <TableCell>الحالة</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {selectedDetails.expected_files.map((ef) => (
                      <TableRow key={ef.id}>
                        <TableCell>{ef.file_pattern}</TableCell>
                        <TableCell>{ef.frequency}</TableCell>
                        <TableCell>{ef.status === 'received' ? 'تم الرفع' : 'معلق'}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </Box>
            )}
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setShowDetailsDialog(false)}>إغلاق</Button>
          </DialogActions>
        </Dialog>
      </Container>
    </Layout>
  )
}