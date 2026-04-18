import { useState } from 'react'
import { useSession, signOut } from 'next-auth/react'
import { 
  AppBar, Toolbar, Typography, Button, Box, Drawer, List, 
  ListItem, ListItemIcon, ListItemText, ListItemButton, 
  Container, IconButton, Menu, MenuItem 
} from '@mui/material'
import { 
  Dashboard, Error, Business, Search, Security, Menu as MenuIcon,
  Person, Logout 
} from '@mui/icons-material'
import { useRouter } from 'next/router'
import { useEffect } from 'react'

const drawerWidth = 240

const menuItems = [
  { text: 'لوحة التحكم', icon: <Dashboard />, path: '/dashboard' },
  { text: 'الاستثناءات', icon: <Error />, path: '/exceptions' },
  { text: 'الشركات', icon: <Business />, path: '/companies' },
  { text: 'البحث والتدقيق', icon: <Search />, path: '/search' },
  { text: 'فحص OFAC', icon: <Security />, path: '/ofac' },
]

export default function Layout({ children }: { children: React.ReactNode }) {
  const { data: session, status } = useSession()
  const router = useRouter()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null)

  useEffect(() => {
    if (status === 'unauthenticated') {
      router.push('/auth/login')
    }
  }, [status, router])

  const handleDrawerToggle = () => setMobileOpen(!mobileOpen)
  const handleMenu = (event: React.MouseEvent<HTMLElement>) => setAnchorEl(event.currentTarget)
  const handleClose = () => setAnchorEl(null)

  if (status === 'loading') {
    return <Typography>جاري التحميل...</Typography>
  }

  if (!session) {
    return null
  }

  const drawer = (
    <Box sx={{ overflow: 'auto' }}>
      <Toolbar />
      <List>
        {menuItems.map((item) => (
          <ListItem key={item.text} disablePadding>
            <ListItemButton 
              onClick={() => { router.push(item.path); setMobileOpen(false) }}
              selected={router.pathname === item.path}
            >
              <ListItemIcon>{item.icon}</ListItemIcon>
              <ListItemText primary={item.text} />
            </ListItemButton>
          </ListItem>
        ))}
      </List>
    </Box>
  )

  return (
    <Box sx={{ display: 'flex' }}>
      <AppBar position="fixed" sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}>
        <Toolbar>
          <IconButton
            color="inherit"
            edge="start"
            onClick={handleDrawerToggle}
            sx={{ mr: 2, display: { sm: 'none' } }}
          >
            <MenuIcon />
          </IconButton>
          <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1 }}>
            منصة ACH
          </Typography>
          <IconButton onClick={handleMenu} color="inherit">
            <Person />
          </IconButton>
          <Menu
            anchorEl={anchorEl}
            open={Boolean(anchorEl)}
            onClose={handleClose}
          >
            <MenuItem onClick={() => { signOut(); handleClose() }}>
              <ListItemIcon><Logout fontSize="small" /></ListItemIcon>
              <ListItemText>خروج</ListItemText>
            </MenuItem>
          </Menu>
        </Toolbar>
      </AppBar>
      
      <Box
        component="nav"
        sx={{ width: { sm: drawerWidth }, flexShrink: { sm: 0 } }}
      >
        <Drawer
          variant="temporary"
          open={mobileOpen}
          onClose={handleDrawerToggle}
          ModalProps={{ keepMounted: true }}
          sx={{
            display: { xs: 'block', sm: 'none' },
            '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth },
          }}
        >
          {drawer}
        </Drawer>
        <Drawer
          variant="permanent"
          sx={{
            display: { xs: 'none', sm: 'block' },
            '& .MuiDrawer-paper': { boxSizing: 'border-box', width: drawerWidth },
          }}
          open
        >
          {drawer}
        </Drawer>
      </Box>
      
      <Box
        component="main"
        sx={{ flexGrow: 1, p: 3, width: { sm: `calc(100% - ${drawerWidth}px)` } }}
      >
        <Toolbar />
        {children}
      </Box>
    </Box>
  )
}