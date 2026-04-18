import { useState, useEffect } from 'react'
import Layout from '../../components/Layout'
import { 
  Container, Typography, Table, TableBody, TableCell, 
  TableContainer, TableHead, TableRow, Chip, Button, 
  Box, TextField, MenuItem, Paper, Dialog, DialogTitle,
  DialogContent, DialogActions, IconButton 
} from '@mui/material'
import { Refresh, CheckCircle, Cancel } from '@mui/icons-material'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface Exception {
  id: string
  file_id: string
  exception_type: string
  exception_message: string
  line_number: number
  raw_record: string
  severity: string
  resolved: boolean
  created_at: string
}

export default function ExceptionsPage() {
  const [exceptions, setExceptions] = useState<Exception[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<'all' | 'resolved' | 'unresolved'>('all')
  const [selectedException, setSelectedException] = useState<Exception | null>(null)

  const fetchExceptions = async () => {
    setLoading(true)
    try {
      const resolved = filter === 'resolved' ? true : filter === 'unresolved' ? false : undefined
      const params = resolved !== undefined ? { resolved } : {}
      const response = await axios.get(`${API_URL}/api/v1/exceptions/`, { params })
      setExceptions(response.data)
    } catch (error) {
      console.error('Error fetching exceptions:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchExceptions()
  }, [filter])

  const handleResolve = async (id: string) => {
    try {
      await axios.put(`${API_URL}/api/v1/exceptions/${id}/resolve`)
      fetchExceptions()
    } catch (error) {
      console.error('Error resolving exception:', error)
    }
  }

  const handleUnresolve = async (id: string) => {
    try {
      await axios.put(`${API_URL}/api/v1/exceptions/${id}/unresolve`)
      fetchExceptions()
    } catch (error) {
      console.error('Error unresolving exception:', error)
    }
  }

  return (
    <Layout>
      <Container maxWidth="xl">
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 3 }}>
          <Typography variant="h5">الاستثناءات</Typography>
          <Box sx={{ display: 'flex', gap: 2 }}>
            <TextField
              select
              size="small"
              value={filter}
              onChange={(e) => setFilter(e.target.value as any)}
            >
              <MenuItem value="all">الكل</MenuItem>
              <MenuItem value="unresolved">غير محلول</MenuItem>
              <MenuItem value="resolved">محلول</MenuItem>
            </TextField>
            <IconButton onClick={fetchExceptions}>
              <Refresh />
            </IconButton>
          </Box>
        </Box>

        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>النوع</TableCell>
                <TableCell>الرسالة</TableCell>
                <TableCell>رقم السطر</TableCell>
                <TableCell>الخطورة</TableCell>
                <TableCell>الحالة</TableCell>
                <TableCell>الإجراءات</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {exceptions.map((exc) => (
                <TableRow 
                  key={exc.id} 
                  hover 
                  sx={{ cursor: 'pointer' }}
                  onClick={() => setSelectedException(exc)}
                >
                  <TableCell>{exc.exception_type}</TableCell>
                  <TableCell>{exc.exception_message}</TableCell>
                  <TableCell>{exc.line_number}</TableCell>
                  <TableCell>
                    <Chip 
                      label={exc.severity === 'error' ? 'خطأ' : 'تحذير'}
                      color={exc.severity === 'error' ? 'error' : 'warning'}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>
                    <Chip 
                      label={exc.resolved ? 'محلول' : 'غير حل'}
                      color={exc.resolved ? 'success' : 'error'}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>
                    {exc.resolved ? (
                      <IconButton onClick={(e) => { e.stopPropagation(); handleUnresolve(exc.id) }}>
                        <Cancel />
                      </IconButton>
                    ) : (
                      <IconButton onClick={(e) => { e.stopPropagation(); handleResolve(exc.id) }}>
                        <CheckCircle />
                      </IconButton>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>

        <Dialog open={!!selectedException} onClose={() => setSelectedException(null)} maxWidth="md">
          <DialogTitle>تفاصيل الاستثناء</DialogTitle>
          <DialogContent>
            {selectedException && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="body2"><strong>النوع:</strong> {selectedException.exception_type}</Typography>
                <Typography variant="body2"><strong>الرسالة:</strong> {selectedException.exception_message}</Typography>
                <Typography variant="body2"><strong>رقم السطر:</strong> {selectedException.line_number}</Typography>
                <Typography variant="body2" sx={{ mt: 2 }}><strong>السجل الخام:</strong></Typography>
                <Paper sx={{ p: 2, bgcolor: '#f5f5f5', fontFamily: 'monospace', wordBreak: 'break-all' }}>
                  {selectedException.raw_record}
                </Paper>
              </Box>
            )}
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setSelectedException(null)}>إغلاق</Button>
          </DialogActions>
        </Dialog>
      </Container>
    </Layout>
  )
}