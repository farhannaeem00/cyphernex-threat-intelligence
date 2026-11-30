
import { useState } from 'react'
import { Activity, Database, RefreshCw } from 'lucide-react'
import api from '../../services/api'

type IngestionStats = {
  records_received?: number
  documents_created?: number
  documents_skipped?: number
  indicators_created?: number
  indicator_links_created?: number
  records_skipped_invalid?: number
}

type Source = {
  id: string
  name: string
  description: string
  endpoint: string
}

const sources: Source[] = [
  {
    id: 'urlhaus',
    name: 'URLhaus',
    description: 'Malware URL intelligence feed',
    endpoint: '/api/ingestion/urlhaus',
  },
  {
    id: 'malwarebazaar',
    name: 'MalwareBazaar',
    description: 'Malware samples and file hash intelligence',
    endpoint: '/api/ingestion/malwarebazaar',
  },
  {
    id: 'feodo-tracker',
    name: 'Feodo Tracker',
    description: 'Botnet command-and-control server intelligence',
    endpoint: '/api/ingestion/feodo-tracker',
  },
  {
    id: 'sslbl',
    name: 'SSLBL',
    description: 'Malicious SSL certificate and SHA1 intelligence',
    endpoint: '/api/ingestion/sslbl',
  },
]

const metricLabels: {
  key: keyof IngestionStats
  label: string
}[] = [
  { key: 'records_received', label: 'Records received' },
  { key: 'documents_created', label: 'Documents created' },
  { key: 'documents_skipped', label: 'Documents skipped' },
  { key: 'indicators_created', label: 'Indicators created' },
  { key: 'indicator_links_created', label: 'Indicator links created' },
  { key: 'records_skipped_invalid', label: 'Invalid records skipped' },
]

const recordOptions = [5, 10, 25, 50, 100]

export default function Ingestion() {
  const [limits, setLimits] = useState<Record<string, number>>({
    urlhaus: 5,
    malwarebazaar: 5,
    'feodo-tracker': 5,
    sslbl: 5,
  })

  const [loading, setLoading] = useState<Record<string, boolean>>({})
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [results, setResults] = useState<Record<string, IngestionStats>>({})

  async function startIngestion(source: Source) {
    const selectedLimit = limits[source.id]

    setLoading((previous) => ({
      ...previous,
      [source.id]: true,
    }))

    setErrors((previous) => ({
      ...previous,
      [source.id]: '',
    }))

    setResults((previous) => {
      const updated = { ...previous }
      delete updated[source.id]
      return updated
    })

    try {
      const response = await api.post(
        `${source.endpoint}?limit=${selectedLimit}`
      )

      setResults((previous) => ({
        ...previous,
        [source.id]: response.data.stats ?? response.data,
      }))
    } catch (err: any) {
      setErrors((previous) => ({
        ...previous,
        [source.id]:
          err.response?.data?.detail ??
          err.response?.data?.message ??
          err.message ??
          'Ingestion failed. Check the backend logs.',
      }))
    } finally {
      setLoading((previous) => ({
        ...previous,
        [source.id]: false,
      }))
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">
          Data Ingestion
        </h1>
        <p className="mt-2 text-sm text-slate-400">
          Import real threat intelligence from external sources into CypherNex.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
        {sources.map((source) => {
          const isLoading = Boolean(loading[source.id])
          const stats = results[source.id]
          const error = errors[source.id]

          return (
            <section
              key={source.id}
              className="rounded-xl border border-slate-800 bg-[#101a2b] p-6"
            >
              <div className="flex items-center gap-3">
                <Database
                  className="shrink-0 text-teal-400"
                  size={24}
                />

                <div>
                  <h2 className="font-semibold text-white">
                    {source.name}
                  </h2>
                  <p className="text-xs text-slate-400">
                    {source.description}
                  </p>
                </div>
              </div>

              <div className="mt-6">
                <label
                  htmlFor={`${source.id}-limit`}
                  className="mb-2 block text-sm text-slate-300"
                >
                  Number of records
                </label>

                <select
                  id={`${source.id}-limit`}
                  value={limits[source.id]}
                  onChange={(event) =>
                    setLimits((previous) => ({
                      ...previous,
                      [source.id]: Number(event.target.value),
                    }))
                  }
                  className="w-full rounded-lg border border-slate-700 bg-slate-900 p-3 text-white"
                  disabled={isLoading}
                >
                  {recordOptions.map((value) => (
                    <option key={value} value={value}>
                      {value} records
                    </option>
                  ))}
                </select>
              </div>

              <button
                onClick={() => startIngestion(source)}
                disabled={isLoading}
                className="mt-5 flex items-center gap-2 rounded-lg bg-teal-500 px-5 py-3 text-sm font-semibold text-slate-950 transition-colors hover:bg-teal-400 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isLoading ? (
                  <RefreshCw
                    size={17}
                    className="animate-spin"
                  />
                ) : (
                  <Activity size={17} />
                )}

                {isLoading ? 'Ingesting...' : 'Start Ingestion'}
              </button>

              {isLoading && (
                <p className="mt-3 text-sm text-teal-300">
                  Fetching and processing threat intelligence...
                </p>
              )}

              {error && (
                <p className="mt-4 break-words rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">
                  {error}
                </p>
              )}

              {stats && (
                <div className="mt-5 border-t border-slate-700 pt-5">
                  <h3 className="mb-4 text-sm font-semibold text-teal-300">
                    Ingestion Results
                  </h3>

                  <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                    {metricLabels.map((metric) => (
                      <div
                        key={metric.key}
                        className="rounded-lg border border-slate-800 bg-slate-900/70 p-3"
                      >
                        <p className="text-xs leading-5 text-slate-400">
                          {metric.label}
                        </p>

                        <p className="mt-2 text-xl font-bold text-teal-300">
                          {stats[metric.key] ?? 0}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </section>
          )
        })}
      </div>
    </div>
  )
}
