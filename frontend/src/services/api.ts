import axios from 'axios'
export type * from '../types/api'
import type {
  BackendHealth,
  GraphResponse,
  DocumentGraphResponse,
  SearchResponse,
  InvestigationHistoryResponse,
  InvestigationDetailResponse,
  InvestigationRunRequest,
  InvestigationRunResponse,
  RiskResponse,
} from '../types/api'


const api = axios.create({
  baseURL: '/',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const apiService = {
  health: async () => {
    const { data } = await api.get<BackendHealth>('/health')
    return data
  },

  risks: async (): Promise<RiskResponse> => {
    const response = await api.get<RiskResponse>('/api/risks/')
    return response.data
  },

  runInvestigation: async (payload: InvestigationRunRequest) => {
    const { data } = await api.post<InvestigationRunResponse>(
      '/api/investigations/run',
      payload,
    )
    return data
  },

  graph: async () => {
    // The graph endpoint returns every document, indicator and relationship,
    // so allow more time than the 30s default used by the other calls.
    const { data } = await api.get<GraphResponse>('/api/graph/', {
      timeout: 90000,
    })
    return data
  },


  documentGraph: async (documentId: number): Promise<DocumentGraphResponse> => {
    const { data } = await api.get<DocumentGraphResponse>(
      `/api/graph/documents/${documentId}`,
      { timeout: 60000 },
    )
    return data
  },


  search: async (query: string, limit = 10) => {
    const { data } = await api.get<SearchResponse>('/api/search/', {
      params: { q: query, limit },
    })
    return data
  },

  investigations: async () => {
    const { data } = await api.get<InvestigationHistoryResponse>(
      '/api/investigations/',
    )
    return data
  },

  investigationDetail: async (id: number) => {
    const { data } = await api.get<InvestigationDetailResponse>(
      `/api/investigations/${id}`,
    )
    return data
  },
}

export default api