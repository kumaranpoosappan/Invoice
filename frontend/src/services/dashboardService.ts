import api from './api'
import { DashboardSummary, KPI, ChartData, Activity } from '../types'

export const dashboardService = {
  async getSummary(): Promise<DashboardSummary> {
    const response = await api.get('/dashboard/summary')
    return response.data
  },
  
  async getKPIs(period: string = 'month'): Promise<{ period: string; kpis: KPI[] }> {
    const response = await api.get('/dashboard/kpis', { params: { period } })
    return response.data
  },
  
  async getInvoiceTrend(period: string = 'month'): Promise<ChartData> {
    const response = await api.get('/dashboard/charts/invoice-trend', { params: { period } })
    return response.data
  },
  
  async getInvoiceByStatus(): Promise<{ data: { name: string; value: number; color: string }[] }> {
    const response = await api.get('/dashboard/charts/invoice-by-status')
    return response.data
  },
  
  async getInvoiceByVendor(limit: number = 10): Promise<{ vendors: { name: string; count: number; amount: number }[] }> {
    const response = await api.get('/dashboard/charts/invoice-by-vendor', { params: { limit } })
    return response.data
  },
  
  async getAmountByMonth(year: number = 2026): Promise<{ year: number; data: { month: string; amount: number; count: number }[] }> {
    const response = await api.get('/dashboard/charts/amount-by-month', { params: { year } })
    return response.data
  },
  
  async getRecentActivity(limit: number = 10): Promise<{ activities: Activity[] }> {
    const response = await api.get('/dashboard/recent-activity', { params: { limit } })
    return response.data
  },
}
