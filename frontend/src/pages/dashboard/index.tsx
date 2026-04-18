import { GetServerSideProps } from 'next'
import { getSession } from 'next-auth/react'
import Dashboard from './index'

export default function ProtectedDashboard() {
  return <Dashboard />
}

export const getServerSideProps: GetServerSideProps = async (context) => {
  const session = await getSession(context)
  
  if (!session) {
    return {
      redirect: {
        destination: '/auth/login',
        permanent: false,
      },
    }
  }
  
  return {
    props: { session },
  }
}