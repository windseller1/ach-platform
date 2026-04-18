import { useState } from 'react'
import Layout from '../../components/Layout'
import { 
  Container, Typography, TextField, Button, Box, Grid, 
  Paper, Table, TableBody, TableCell, TableContainer, 
  TableHead, TableRow, Slider, Alert, Chip 
} from '@mui/material'
import { Search, CheckCircle, Warning } from '@mui/icons-material'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface OFACMatch {
  sdn_name: string
  first_name?: string
  last_name?: string
  entity_id: string
  program: string
  similarity_score: number
  match_type: string
}

export default function OFACPage() {
  const [searchName, setSearchName] = useState('')
  const [threshold, setThreshold] = useState(80)
  const [results, setResults] = useState<OFACMatch[]>([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)

  const handleSearch = async () => {
    if (!searchName.trim()) return
    
    setLoading(true)
    setSearched(true)
    try {
      const response = await axios.post(`${API_URL}/api/v1/ofac/search`, {
        name: searchName,
        threshold: threshold
      })
      setResults(response.data.matches)
    } catch (error) {
      console.error('Error searching OFAC:', error)
    } finally {
      setLoading(false)
    }
  }

  const getScoreColor = (score: number) => {
    if (score >= 95) return 'error'
    if (score >= 85) return 'warning'
    return 'success'
  }

  return (
    <Layout>
      <Container maxWidth="lg">
        <Typography variant="h5" gutterBottom>فحص OFAC (قوائم العقوبات)</Typography>
        
        <Paper sx={{ p: 3, mb: 3 }}>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="اسم الشخص أو الكيان للبحث"
                value={searchName}
                onChange={(e) => setSearchName(e.target.value)}
                placeholder="أدخل الاسم للبحث في قوائم العقوبات"
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <Typography gutterBottom>حد التطابق: {threshold}%</Typography>
              <Slider
                value={threshold}
                onChange={(e, value) => setThreshold(value as number)}
                min={50}
                max={100}
                marks={[
                  { value: 50, label: '50%' },
                  { value: 75, label: '75%' },
                  { value: 100, label: '100%' },
                ]}
              />
            </Grid>
            <Grid item xs={12} md={2}>
              <Button 
                fullWidth 
                variant="contained" 
                onClick={handleSearch}
                disabled={loading || !searchName.trim()}
                startIcon={<Search />}
              >
                {loading ? 'جاري البحث...' : 'بحث'}
              </Button>
            </Grid>
          </Grid>
        </Paper>

        {searched && !loading && (
          <Box sx={{ mb: 3 }}>
            {results.length > 0 ? (
              <Alert severity="warning" icon={<Warning />}>
                تم العثور على {results.length} تطابق المحتمل (قوائم العقوبات)
              </Alert>
            ) : (
              <Alert severity="success" icon={<CheckCircle />}>
                لا توجد تطابقات في قوائم العقوبات
              </Alert>
            )}
          </Box>
        )}

        {results.length > 0 && (
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>نتائج الفحص</Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>الاسم</TableCell>
                    <TableCell>النوع</TableCell>
                    <TableCell>البرنامج</TableCell>
                    <TableCell>نسبة التطابق</TableCell>
                    <TableCell>المعرف</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {results.map((match, index) => (
                    <TableRow key={index} sx={{ bgcolor: match.similarity_score >= 85 ? 'warning.light' : 'inherit' }}>
                      <TableCell>
                        {match.sdn_name}
                        {match.first_name && match.last_name && (
                          <Typography variant="caption" display="block" color="text.secondary">
                            ({match.first_name} {match.last_name})
                          </Typography>
                        )}
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={match.match_type === 'Individual' ? 'فرد' : 'كيان'} 
                          size="small"
                          color={match.match_type === 'Individual' ? 'primary' : 'secondary'}
                        />
                      </TableCell>
                      <TableCell>{match.program}</TableCell>
                      <TableCell>
                        <Chip 
                          label={`${match.similarity_score}%`}
                          color={getScoreColor(match.similarity_score)}
                          size="small"
                        />
                      </TableCell>
                      <TableCell>{match.entity_id}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        )}

        <Paper sx={{ p: 3, mt: 3 }}>
          <Typography variant="h6" gutterBottom>قوائم العقوبات</Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle1" gutterBottom>الأفراد والكيانات المحظورة (SDN)</Typography>
              <Typography variant="body2" color="text.secondary">
                قائمة Specially Designated Nationals - تتضمن الأفراد والكيانات المحظورة من التعامل
              </Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle1" gutterBottom>الدول الخاضعة للعقوبات</Typography>
              <Typography variant="body2" color="text.secondary">
                قائمة الدول المحظورة أو المقيدة للتعاملات المالية (مثل Iran, North Korea, Syria)
              </Typography>
            </Grid>
          </Grid>
        </Paper>
      </Container>
    </Layout>
  )
}