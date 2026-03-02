import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import {
  TrendingUp,
  TrendingDown,
  FileText,
  Clock,
  CheckCircle,
  XCircle,
  FileEdit,
} from 'lucide-react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  Legend,
} from 'recharts'
import { dashboardService } from '../services/dashboardService'
import { formatCurrency, formatRelativeTime, getActivityIcon } from '../lib/utils'

export default function DashboardPage() {
  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ['dashboard-summary'],
    queryFn: dashboardService.getSummary,
  })
  
  const { data: kpisData } = useQuery({
    queryKey: ['dashboard-kpis'],
    queryFn: () => dashboardService.getKPIs('month'),
  })
  
  const { data: trendData } = useQuery({
    queryKey: ['invoice-trend'],
    queryFn: () => dashboardService.getInvoiceTrend('month'),
  })
  
  const { data: statusData } = useQuery({
    queryKey: ['invoice-by-status'],
    queryFn: dashboardService.getInvoiceByStatus,
  })
  
  const { data: vendorData } = useQuery({
    queryKey: ['invoice-by-vendor'],
    queryFn: () => dashboardService.getInvoiceByVendor(5),
  })
  
  const { data: activityData } = useQuery({
    queryKey: ['recent-activity'],
    queryFn: () => dashboardService.getRecentActivity(5),
  })
  
  // Transform trend data for chart
  const trendChartData = trendData?.labels.map((label, index) => ({
    name: label,
    received: trendData.datasets[0]?.data[index] || 0,
    processed: trendData.datasets[1]?.data[index] || 0,
    pending: trendData.datasets[2]?.data[index] || 0,
  })) || []
  
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 mt-1">Overview of your invoice processing</p>
      </div>
      
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
        <SummaryCard
          title="Total Invoices"
          value={summary?.total_invoices || 0}
          icon={FileText}
          color="blue"
          loading={summaryLoading}
        />
        <SummaryCard
          title="Pending"
          value={summary?.pending_invoices || 0}
          icon={Clock}
          color="yellow"
          loading={summaryLoading}
        />
        <SummaryCard
          title="Approved"
          value={summary?.approved_invoices || 0}
          icon={CheckCircle}
          color="green"
          loading={summaryLoading}
        />
        <SummaryCard
          title="Rejected"
          value={summary?.rejected_invoices || 0}
          icon={XCircle}
          color="red"
          loading={summaryLoading}
        />
        <DraftCard
          count={summary?.draft_invoices || 0}
          loading={summaryLoading}
        />
      </div>
      
      {/* KPIs */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {kpisData?.kpis.map((kpi) => (
          <KPICard key={kpi.id} kpi={kpi} />
        ))}
      </div>
      
      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Invoice Trend Chart */}
        <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Invoice Trend</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trendChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="received" stroke="#3b82f6" strokeWidth={2} />
                <Line type="monotone" dataKey="processed" stroke="#10b981" strokeWidth={2} />
                <Line type="monotone" dataKey="pending" stroke="#f59e0b" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        {/* Status Pie Chart */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">By Status</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={statusData?.data || []}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {statusData?.data.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
      
      {/* Bottom Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Top Vendors Chart */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Vendors</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={vendorData?.vendors || []} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis type="number" tick={{ fontSize: 12 }} />
                <YAxis dataKey="name" type="category" width={100} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#3b82f6" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        {/* Recent Activity */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
          <div className="space-y-4">
            {activityData?.activities.map((activity) => (
              <div key={activity.id} className="flex items-start gap-3">
                <div className="text-2xl">{getActivityIcon(activity.type)}</div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {activity.invoice_number}
                  </p>
                  <p className="text-xs text-gray-500">
                    {activity.vendor} • {formatCurrency(activity.amount)}
                  </p>
                </div>
                <div className="text-xs text-gray-400">
                  {formatRelativeTime(activity.timestamp)}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

// Summary Card Component
interface SummaryCardProps {
  title: string
  value: number
  icon: React.ElementType
  color: 'blue' | 'yellow' | 'green' | 'red'
  loading?: boolean
}

function SummaryCard({ title, value, icon: Icon, color, loading }: SummaryCardProps) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    yellow: 'bg-yellow-50 text-yellow-600',
    green: 'bg-green-50 text-green-600',
    red: 'bg-red-50 text-red-600',
  }
  
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          {loading ? (
            <div className="h-8 w-16 bg-gray-200 animate-pulse rounded mt-1"></div>
          ) : (
            <p className="text-2xl font-bold text-gray-900 mt-1">{value.toLocaleString()}</p>
          )}
        </div>
        <div className={`w-12 h-12 rounded-lg flex items-center justify-center ${colorClasses[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
      </div>
    </div>
  )
}

// KPI Card Component
interface KPICardProps {
  kpi: {
    id: string
    label: string
    value: number
    unit: string
    trend: number
    trend_direction: 'up' | 'down'
    is_positive: boolean
  }
}

function KPICard({ kpi }: KPICardProps) {
  const TrendIcon = kpi.trend_direction === 'up' ? TrendingUp : TrendingDown
  const trendColor = kpi.is_positive ? 'text-green-600' : 'text-red-600'
  
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
      <p className="text-sm text-gray-500">{kpi.label}</p>
      <div className="flex items-end gap-2 mt-2">
        <span className="text-2xl font-bold text-gray-900">
          {kpi.value}
          <span className="text-sm font-normal text-gray-500 ml-1">{kpi.unit}</span>
        </span>
        <span className={`flex items-center text-sm ${trendColor}`}>
          <TrendIcon className="w-4 h-4 mr-0.5" />
          {Math.abs(kpi.trend)}%
        </span>
      </div>
    </div>
  )
}

// Draft Card Component with Link
interface DraftCardProps {
  count: number
  loading?: boolean
}

function DraftCard({ count, loading }: DraftCardProps) {
  return (
    <Link to="/invoices?status=draft" className="block">
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 hover:border-amber-300 hover:shadow-md transition-all cursor-pointer">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-500">Drafts</p>
            {loading ? (
              <div className="h-8 w-16 bg-gray-200 animate-pulse rounded mt-1"></div>
            ) : (
              <p className="text-2xl font-bold text-gray-900 mt-1">{count.toLocaleString()}</p>
            )}
          </div>
          <div className="w-12 h-12 rounded-lg flex items-center justify-center bg-amber-50 text-amber-600">
            <FileEdit className="w-6 h-6" />
          </div>
        </div>
        <p className="text-xs text-amber-600 mt-2">Click to view drafts →</p>
      </div>
    </Link>
  )
}
