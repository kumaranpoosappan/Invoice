import { useQuery } from '@tanstack/react-query'
import {
  Link2,
  CheckCircle,
  XCircle,
  RefreshCw,
  Settings,
  ArrowRight,
} from 'lucide-react'
import api from '../services/api'
import { formatDateTime, cn } from '../lib/utils'
import { ExternalSystem } from '../types'

export default function SystemsPage() {
  const { data, isLoading, refetch } = useQuery({
    queryKey: ['external-systems'],
    queryFn: async () => {
      const response = await api.get('/systems')
      return response.data
    },
  })
  
  const handleSync = async (systemId: string) => {
    try {
      await api.post(`/systems/${systemId}/sync`)
      refetch()
    } catch (error) {
      console.error('Sync failed:', error)
    }
  }
  
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'connected':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'disconnected':
        return <XCircle className="w-5 h-5 text-gray-400" />
      case 'error':
        return <XCircle className="w-5 h-5 text-red-500" />
      default:
        return null
    }
  }
  
  const getStatusBadge = (status: string) => {
    const classes = {
      connected: 'bg-green-100 text-green-800',
      disconnected: 'bg-gray-100 text-gray-800',
      error: 'bg-red-100 text-red-800',
    }
    return classes[status as keyof typeof classes] || 'bg-gray-100 text-gray-800'
  }
  
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Connected Systems</h1>
          <p className="text-gray-500 mt-1">Manage SAP and non-SAP system integrations</p>
        </div>
        <button className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors">
          <Link2 className="w-4 h-4" />
          Add Connection
        </button>
      </div>
      
      {/* Systems Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {isLoading ? (
          [...Array(4)].map((_, i) => (
            <div key={i} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
              <div className="animate-pulse">
                <div className="h-6 bg-gray-200 rounded w-1/3 mb-4"></div>
                <div className="h-4 bg-gray-200 rounded w-2/3"></div>
              </div>
            </div>
          ))
        ) : (
          data?.systems?.map((system: ExternalSystem) => (
            <div
              key={system.id}
              className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 hover:shadow-md transition-shadow"
            >
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-4">
                  <div className="p-3 bg-gray-100 rounded-lg">
                    <Link2 className="w-6 h-6 text-gray-600" />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{system.name}</h3>
                    <p className="text-sm text-gray-500 mt-0.5">{system.type}</p>
                    <div className="flex items-center gap-2 mt-3">
                      {getStatusIcon(system.status)}
                      <span className={cn(
                        'text-xs font-medium px-2 py-0.5 rounded-full capitalize',
                        getStatusBadge(system.status)
                      )}>
                        {system.status}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
              
              {system.last_sync && (
                <p className="text-xs text-gray-400 mt-4">
                  Last synced: {formatDateTime(system.last_sync)}
                </p>
              )}
              
              <div className="flex items-center gap-3 mt-4 pt-4 border-t border-gray-100">
                {system.status === 'connected' && (
                  <button
                    onClick={() => handleSync(system.id)}
                    className="flex items-center gap-2 px-3 py-1.5 text-sm border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                  >
                    <RefreshCw className="w-4 h-4" />
                    Sync Now
                  </button>
                )}
                <button className="flex items-center gap-2 px-3 py-1.5 text-sm border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
                  <Settings className="w-4 h-4" />
                  Configure
                </button>
                <button className="ml-auto flex items-center gap-1 text-sm text-primary-600 hover:text-primary-700">
                  View Details
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))
        )}
      </div>
      
      {/* SAP Connection Info */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">SAP Integration Guide</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-4 bg-blue-50 rounded-lg">
            <h3 className="font-medium text-blue-900 mb-2">RFC Connection</h3>
            <p className="text-sm text-blue-700">
              Connect to SAP ECC/S4HANA using RFC/BAPI calls. Requires SAP NetWeaver RFC SDK.
            </p>
          </div>
          <div className="p-4 bg-green-50 rounded-lg">
            <h3 className="font-medium text-green-900 mb-2">OData Services</h3>
            <p className="text-sm text-green-700">
              Use SAP Gateway OData services for cloud-friendly API integration.
            </p>
          </div>
          <div className="p-4 bg-purple-50 rounded-lg">
            <h3 className="font-medium text-purple-900 mb-2">IDoc Processing</h3>
            <p className="text-sm text-purple-700">
              Process incoming and outgoing IDocs for document exchange.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
