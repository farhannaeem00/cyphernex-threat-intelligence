
import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  FileText,
  UploadCloud,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  Network,
  X,
  Eye,
  Loader2,
  Globe,
  Server,
  Fingerprint,
  Link2,
  Shield,
  Activity,
} from 'lucide-react'

import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  Handle,
  Position,
  type Node,
  type Edge,
  type NodeProps,
} from '@xyflow/react'

import api, { apiService } from '../../../services/api'
import type { DocumentGraphResponse } from '../../../services/api'

// --------------------------------------------------
// Types
// --------------------------------------------------

type UploadedDocument = {
  id: number
  title: string
  original_filename: string
  file_type: string
  status: string
  created_at: string | null
  sha256_hash: string | null
}

type FlowNodeData = {
  label: string
  category: string
  subtitle: string
}

type DocumentGraphNode = DocumentGraphResponse['nodes'][number]
type DocumentGraphEdge = DocumentGraphResponse['edges'][number]
type GraphItem = DocumentGraphNode | DocumentGraphEdge

type LayoutPoint = {
  x: number
  y: number
  vx: number
  vy: number
}

// --------------------------------------------------
// Visual configuration
// --------------------------------------------------

const NODE_WIDTH = 156
const NODE_HEIGHT = 132

const INDICATOR_STYLES: Record<
  string,
  {
    label: string
    color: string
    border: string
    background: string
    glow: string
    icon: typeof Server
  }
> = {
  ip: {
    label: 'IP ADDRESS',
    color: 'text-orange-300',
    border: 'border-orange-400/60',
    background: 'bg-orange-400/15',
    glow: 'shadow-orange-500/20',
    icon: Server,
  },
  hostname: {
    label: 'DOMAIN',
    color: 'text-purple-300',
    border: 'border-purple-400/60',
    background: 'bg-purple-400/15',
    glow: 'shadow-purple-500/20',
    icon: Globe,
  },
  url: {
    label: 'URL',
    color: 'text-cyan-300',
    border: 'border-cyan-400/60',
    background: 'bg-cyan-400/15',
    glow: 'shadow-cyan-500/20',
    icon: Link2,
  },
  sha256: {
    label: 'SHA-256',
    color: 'text-rose-300',
    border: 'border-rose-400/60',
    background: 'bg-rose-400/15',
    glow: 'shadow-rose-500/20',
    icon: Fingerprint,
  },
  sha1: {
    label: 'SHA-1',
    color: 'text-amber-300',
    border: 'border-amber-400/60',
    background: 'bg-amber-400/15',
    glow: 'shadow-amber-500/20',
    icon: Fingerprint,
  },
  md5: {
    label: 'MD5',
    color: 'text-indigo-300',
    border: 'border-indigo-400/60',
    background: 'bg-indigo-400/15',
    glow: 'shadow-indigo-500/20',
    icon: Fingerprint,
  },
}

const DEFAULT_INDICATOR_STYLE = {
  label: 'INDICATOR',
  color: 'text-sky-300',
  border: 'border-sky-400/60',
  background: 'bg-sky-400/15',
  glow: 'shadow-sky-500/20',
  icon: Network,
}

// --------------------------------------------------
// Circular document node
// --------------------------------------------------

function DocumentFlowNode({
  data,
  selected,
}: NodeProps<Node<FlowNodeData>>) {
  return (
    <div className="relative flex h-[132px] w-[156px] flex-col items-center">
      <Handle
        type="target"
        position={Position.Left}
        className="!left-[30px] !top-[43px] !h-2 !w-2 !border-0 !bg-teal-300 !opacity-0"
      />

      <div
        className={`relative flex h-[86px] w-[86px] shrink-0 items-center justify-center rounded-full border bg-gradient-to-br from-teal-400/25 via-teal-500/10 to-cyan-500/10 shadow-[0_0_32px_rgba(20,184,166,0.16)] transition-all duration-200 ${
          selected
            ? 'scale-110 border-teal-200 shadow-[0_0_38px_rgba(45,212,191,0.45)] ring-4 ring-teal-400/20'
            : 'border-teal-400/70 hover:scale-105 hover:border-teal-200 hover:shadow-[0_0_34px_rgba(45,212,191,0.35)]'
        }`}
      >
        <div className="absolute inset-[6px] rounded-full border border-teal-300/20" />

        <div className="flex h-14 w-14 items-center justify-center rounded-full bg-teal-400/10">
          <FileText size={27} className="text-teal-200" />
        </div>

        <span className="absolute -right-1 top-1 h-3 w-3 rounded-full border-2 border-[#0b1220] bg-teal-300 shadow-[0_0_10px_rgba(45,212,191,0.8)]" />
      </div>

      <div className="mt-2 w-full px-1 text-center">
        <p className="text-[9px] font-bold uppercase tracking-[0.18em] text-teal-300">
          Source document
        </p>

        <p
          title={data.label}
          className="mx-auto mt-1 max-w-[150px] truncate text-[11px] font-semibold text-slate-100"
        >
          {data.label}
        </p>
      </div>

      <Handle
        type="source"
        position={Position.Right}
        className="!right-[30px] !top-[43px] !h-2 !w-2 !border-0 !bg-teal-300 !opacity-0"
      />
    </div>
  )
}

// --------------------------------------------------
// Circular indicator node
// --------------------------------------------------

function IndicatorFlowNode({
  data,
  selected,
}: NodeProps<Node<FlowNodeData>>) {
  const category = data.category.toLowerCase()
  const config = INDICATOR_STYLES[category] ?? DEFAULT_INDICATOR_STYLE
  const Icon = config.icon

  return (
    <div className="relative flex h-[132px] w-[156px] flex-col items-center">
      <Handle
        type="target"
        position={Position.Left}
        className="!left-[35px] !top-[39px] !h-2 !w-2 !border-0 !bg-slate-300 !opacity-0"
      />

      <div
        className={`relative flex h-[76px] w-[76px] shrink-0 items-center justify-center rounded-full border bg-gradient-to-br from-white/[0.08] to-transparent shadow-xl transition-all duration-200 ${config.border} ${config.glow} ${
          selected
            ? 'scale-110 border-teal-200 ring-4 ring-teal-400/20 shadow-[0_0_32px_rgba(45,212,191,0.3)]'
            : 'hover:scale-105 hover:brightness-125'
        }`}
      >
        <div className="absolute inset-[5px] rounded-full border border-white/[0.08]" />

        <div className={`flex h-12 w-12 items-center justify-center rounded-full ${config.background}`}>
          <Icon size={23} className={config.color} />
        </div>

        <span className={`absolute bottom-1 right-0 h-2.5 w-2.5 rounded-full border-2 border-[#0b1220] ${config.background}`} />
      </div>

      <div className="mt-2 w-full px-1 text-center">
        <p className={`text-[9px] font-bold uppercase tracking-[0.16em] ${config.color}`}>
          {config.label}
        </p>

        <p
          title={data.label}
          className="mx-auto mt-1 max-w-[150px] truncate font-mono text-[10px] text-slate-200"
        >
          {data.label}
        </p>
      </div>

      <Handle
        type="source"
        position={Position.Right}
        className="!right-[35px] !top-[39px] !h-2 !w-2 !border-0 !bg-slate-300 !opacity-0"
      />
    </div>
  )
}

const nodeTypes = {
  documentNode: DocumentFlowNode,
  indicatorNode: IndicatorFlowNode,
}

// --------------------------------------------------
// Relationship styles
// --------------------------------------------------

const RELATIONSHIP_STYLES: Record<
  string,
  {
    label: string
    color: string
    dashed: boolean
  }
> = {
  contains_indicator: {
    label: 'Contains indicator',
    color: '#64748b',
    dashed: false,
  },
  connected_to: {
    label: 'Explicitly connected',
    color: '#2dd4bf',
    dashed: false,
  },
  observed_shared_indicator: {
    label: 'Shared indicator',
    color: '#f472b6',
    dashed: false,
  },
  observed_shared_tag: {
    label: 'Shared tags',
    color: '#f59e0b',
    dashed: true,
  },
  observed_shared_reporter: {
    label: 'Shared reporter',
    color: '#38bdf8',
    dashed: true,
  },
  observed_shared_url_path: {
    label: 'Shared URL path',
    color: '#a78bfa',
    dashed: true,
  },
  observed_temporal_proximity: {
    label: 'Temporal proximity',
    color: '#34d399',
    dashed: true,
  },
}

function getRelationshipStyle(type: string) {
  return (
    RELATIONSHIP_STYLES[type] ?? {
      label: type.replaceAll('_', ' '),
      color: '#94a3b8',
      dashed: true,
    }
  )
}

// --------------------------------------------------
// Force-directed graph layout
// --------------------------------------------------

function calculateGraphLayout(
  graph: DocumentGraphResponse,
): Map<string, { x: number; y: number }> {
  const graphNodes = graph.nodes
  const count = graphNodes.length
  const positions = new Map<string, { x: number; y: number }>()

  if (count === 0) return positions

  if (count === 1) {
    positions.set(graphNodes[0].id, { x: 0, y: 0 })
    return positions
  }

  const points: LayoutPoint[] = graphNodes.map((node, index) => {
    if (node.type === 'document') {
      return { x: 0, y: 0, vx: 0, vy: 0 }
    }

    const indicatorIndex = graphNodes
      .slice(0, index)
      .filter((item) => item.type === 'indicator').length

    const angle = indicatorIndex * Math.PI * (3 - Math.sqrt(5))
    const radius = 280 + Math.sqrt(indicatorIndex) * 38

    return {
      x: Math.cos(angle) * radius,
      y: Math.sin(angle) * radius,
      vx: 0,
      vy: 0,
    }
  })

  const indexById = new Map(
    graphNodes.map((node, index) => [node.id, index]),
  )

  const validEdges = graph.edges
    .map((edge) => ({
      source: indexById.get(edge.source),
      target: indexById.get(edge.target),
      type: edge.relationship_type,
    }))
    .filter(
      (
        edge,
      ): edge is {
        source: number
        target: number
        type: string
      } => edge.source !== undefined && edge.target !== undefined,
    )

  const iterations = count > 100 ? 75 : 110
  const repulsion = 14500
  const springStrength = 0.006
  const gravity = 0.004
  const idealDistance = 260

  for (let iteration = 0; iteration < iterations; iteration++) {
    const forces = points.map(() => ({ x: 0, y: 0 }))

    // Node-to-node repulsion
    for (let i = 0; i < count; i++) {
      for (let j = i + 1; j < count; j++) {
        let dx = points[j].x - points[i].x
        let dy = points[j].y - points[i].y

        const distanceSquared = Math.max(dx * dx + dy * dy, 100)
        const distance = Math.sqrt(distanceSquared)

        if (distance < 0.01) {
          dx = 1
          dy = 0
        }

        const force = repulsion / distanceSquared
        const fx = (dx / distance) * force
        const fy = (dy / distance) * force

        forces[i].x -= fx
        forces[i].y -= fy
        forces[j].x += fx
        forces[j].y += fy
      }
    }

    // Spring attraction along actual graph relationships
    for (const edge of validEdges) {
      const source = points[edge.source]
      const target = points[edge.target]

      const dx = target.x - source.x
      const dy = target.y - source.y
      const distance = Math.max(Math.sqrt(dx * dx + dy * dy), 0.01)

      const preferredDistance =
        edge.type === 'connected_to' ? 210 : idealDistance

      const force = (distance - preferredDistance) * springStrength
      const fx = (dx / distance) * force
      const fy = (dy / distance) * force

      forces[edge.source].x += fx
      forces[edge.source].y += fy
      forces[edge.target].x -= fx
      forces[edge.target].y -= fy
    }

    // Gentle center gravity and damped movement
    const cooling = 1 - iteration / (iterations * 1.25)

    for (let i = 0; i < count; i++) {
      forces[i].x -= points[i].x * gravity
      forces[i].y -= points[i].y * gravity

      points[i].vx = (points[i].vx + forces[i].x * cooling) * 0.72
      points[i].vy = (points[i].vy + forces[i].y * cooling) * 0.72

      const speed = Math.sqrt(
        points[i].vx * points[i].vx +
          points[i].vy * points[i].vy,
      )

      const maxSpeed = 22

      if (speed > maxSpeed) {
        points[i].vx = (points[i].vx / speed) * maxSpeed
        points[i].vy = (points[i].vy / speed) * maxSpeed
      }

      points[i].x += points[i].vx
      points[i].y += points[i].vy
    }
  }

  graphNodes.forEach((node, index) => {
    positions.set(node.id, {
      x: points[index].x - NODE_WIDTH / 2,
      y: points[index].y - NODE_HEIGHT / 2,
    })
  })

  return positions
}

// --------------------------------------------------
// Build React Flow nodes
// --------------------------------------------------

function makeFlowNodes(
  graph: DocumentGraphResponse,
): Node<FlowNodeData>[] {
  const layout = calculateGraphLayout(graph)

  return graph.nodes.map((node) => ({
    id: node.id,
    type: node.type === 'document' ? 'documentNode' : 'indicatorNode',
    position: layout.get(node.id) ?? { x: 0, y: 0 },
    data: {
      label: String(node.label ?? node.id),
      category:
        node.type === 'document'
          ? 'document'
          : node.indicator_type ?? 'indicator',
      subtitle: node.id,
    },
    draggable: true,
  }))
}

// --------------------------------------------------
// Build curved React Flow edges
// --------------------------------------------------

function makeFlowEdges(graph: DocumentGraphResponse): Edge[] {
  const nodeIds = new Set(graph.nodes.map((node) => node.id))

  return graph.edges
    .filter(
      (edge) =>
        nodeIds.has(edge.source) && nodeIds.has(edge.target),
    )
    .map((edge) => {
      const relationship = getRelationshipStyle(
        edge.relationship_type,
      )

      const isExplicit = edge.relationship_type === 'connected_to'
      const isContainment =
        edge.relationship_type === 'contains_indicator'

      return {
        id: edge.id,
        source: edge.source,
        target: edge.target,

        // React Flow's default edge is a smooth Bezier curve.
        type: 'default',

        animated: isExplicit,

        // Keep the canvas clean; full information appears on click.
        label: undefined,

        style: {
          stroke: relationship.color,
          strokeWidth: isExplicit ? 3 : isContainment ? 1.8 : 1.35,
          strokeDasharray: relationship.dashed ? '5 6' : undefined,
          opacity: isExplicit ? 0.95 : isContainment ? 0.55 : 0.68,
        },

        interactionWidth: 18,
        selectable: true,
      }
    })
}

// --------------------------------------------------
// Details panel
// --------------------------------------------------

function GraphDetailsPanel({
  item,
  onClose,
}: {
  item: GraphItem
  onClose: () => void
}) {
  const isEdge = 'relationship_type' in item

  return (
    <aside className="absolute right-4 top-4 z-10 max-h-[calc(100%-2rem)] w-[340px] max-w-[calc(100%-2rem)] overflow-y-auto rounded-xl border border-slate-700/80 bg-[#111d30]/95 p-5 shadow-2xl backdrop-blur-xl">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Activity size={15} className="text-teal-300" />

          <p className="text-xs font-bold uppercase tracking-wider text-teal-300">
            {isEdge ? 'Relationship details' : 'Node details'}
          </p>
        </div>

        <button
          type="button"
          onClick={onClose}
          aria-label="Close details"
          className="rounded-md p-1 text-slate-400 hover:bg-slate-800 hover:text-white"
        >
          <X size={17} />
        </button>
      </div>

      {!isEdge ? (
        <>
          <h3 className="mt-4 break-words text-sm font-semibold leading-6 text-white">
            {item.label}
          </h3>

          <div className="mt-3 inline-flex rounded-md border border-slate-700 bg-slate-800/60 px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-teal-300">
            {item.type}
          </div>

          {item.type === 'indicator' && item.indicator_type && (
            <p className="mt-3 text-xs text-slate-400">
              Category: {item.indicator_type}
            </p>
          )}

          <div className="mt-4 border-t border-slate-700 pt-3">
            <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
              Internal identifier
            </p>

            <p className="mt-2 break-all font-mono text-[11px] leading-5 text-slate-400">
              {item.id}
            </p>
          </div>
        </>
      ) : (
        <>
          <h3 className="mt-4 text-sm font-semibold capitalize text-white">
            {getRelationshipStyle(item.relationship_type).label}
          </h3>

          <div
            className="mt-3 h-1 w-12 rounded-full"
            style={{
              backgroundColor: getRelationshipStyle(
                item.relationship_type,
              ).color,
            }}
          />

          <p className="mt-4 text-xs leading-6 text-slate-300">
            {'description' in item && item.description
              ? item.description
              : 'No additional relationship description was provided.'}
          </p>

          <div className="mt-4 space-y-3 border-t border-slate-700 pt-3 text-xs">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                Source node
              </p>

              <p className="mt-1 break-all font-mono text-slate-300">
                {item.source}
              </p>
            </div>

            <div>
              <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                Target node
              </p>

              <p className="mt-1 break-all font-mono text-slate-300">
                {item.target}
              </p>
            </div>

            <div>
              <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                Confidence
              </p>

              <p className="mt-1 text-slate-300">
                {'confidence' in item && item.confidence != null
                  ? String(item.confidence)
                  : 'Not provided'}
              </p>
            </div>
          </div>
        </>
      )}
    </aside>
  )
}

// --------------------------------------------------
// Document graph modal
// --------------------------------------------------

function DocumentGraphModal({
  document,
  graph,
  loading,
  error,
  onClose,
  onRetry,
}: {
  document: UploadedDocument
  graph: DocumentGraphResponse | null
  loading: boolean
  error: string
  onClose: () => void
  onRetry: () => void
}) {
  const [selectedItem, setSelectedItem] = useState<GraphItem | null>(
    null,
  )

  const nodes = useMemo(
    () => (graph ? makeFlowNodes(graph) : []),
    [graph],
  )

  const edges = useMemo(
    () => (graph ? makeFlowEdges(graph) : []),
    [graph],
  )

  const documentCount =
    graph?.nodes.filter((node) => node.type === 'document').length ?? 0

  const indicatorCount =
    graph?.nodes.filter((node) => node.type === 'indicator').length ?? 0

  const explicitCount =
    graph?.edges.filter(
      (edge) => edge.relationship_type === 'connected_to',
    ).length ?? 0

  const metadataCount =
    graph?.edges.filter(
      (edge) =>
        edge.relationship_type !== 'connected_to' &&
        edge.relationship_type !== 'contains_indicator',
    ).length ?? 0

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-3 backdrop-blur-sm md:p-6"
      role="dialog"
      aria-modal="true"
      aria-labelledby="document-graph-title"
    >
      <section className="flex h-[92vh] w-full max-w-[1500px] flex-col overflow-hidden rounded-2xl border border-slate-700 bg-[#0b1220] shadow-2xl">

        {/* Header */}

        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 px-5 py-4">
          <div className="flex min-w-0 items-center gap-3">
            <div className="rounded-lg bg-teal-400/10 p-2">
              <Network className="text-teal-300" size={21} />
            </div>

            <div className="min-w-0">
              <p className="text-xs font-medium uppercase tracking-wider text-teal-300">
                Document-specific intelligence
              </p>

              <h2
                id="document-graph-title"
                className="mt-1 truncate text-lg font-semibold text-white"
              >
                {document.original_filename || document.title}
              </h2>

              <p className="mt-1 text-xs text-slate-500">
                Document ID #{document.id} · Extracted entities and relationships
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close document graph"
            className="rounded-lg border border-slate-700 p-2 text-slate-400 transition hover:border-slate-500 hover:text-white"
          >
            <X size={19} />
          </button>
        </header>

        {/* Statistics */}

        {graph && (
          <div className="grid grid-cols-2 gap-3 border-b border-slate-800 p-3 md:grid-cols-4 md:px-5">
            {[
              {
                label: 'Document nodes',
                value: documentCount,
                icon: FileText,
                color: 'text-teal-300',
              },
              {
                label: 'Extracted indicators',
                value: indicatorCount,
                icon: Fingerprint,
                color: 'text-sky-300',
              },
              {
                label: 'Explicit links',
                value: explicitCount,
                icon: Link2,
                color: 'text-teal-300',
              },
              {
                label: 'Metadata links',
                value: metadataCount,
                icon: Activity,
                color: 'text-amber-300',
              },
            ].map((stat) => {
              const Icon = stat.icon

              return (
                <div
                  key={stat.label}
                  className="rounded-lg border border-slate-800 bg-[#101a2b] p-3"
                >
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-[10px] text-slate-500 md:text-xs">
                      {stat.label}
                    </p>

                    <Icon size={15} className={stat.color} />
                  </div>

                  <p className="mt-2 text-xl font-semibold tabular-nums text-white">
                    {stat.value}
                  </p>
                </div>
              )
            })}
          </div>
        )}

        {/* Graph canvas */}

        <div className="relative min-h-0 flex-1 bg-[#0b1220]">
          {loading ? (
            <div className="flex h-full flex-col items-center justify-center gap-3 text-sm text-slate-400">
              <Loader2 className="animate-spin text-teal-300" size={28} />
              Loading this document's graph…
            </div>
          ) : error ? (
            <div className="flex h-full flex-col items-center justify-center gap-3 px-6 text-center">
              <AlertCircle className="text-rose-300" size={28} />

              <p className="text-sm text-rose-200">
                Could not load this document's graph.
              </p>

              <p className="max-w-xl text-xs text-slate-400">
                {error}
              </p>

              <button
                type="button"
                onClick={onRetry}
                className="rounded-lg border border-teal-400/30 px-4 py-2 text-xs text-teal-300 hover:bg-teal-400/10"
              >
                Try again
              </button>
            </div>
          ) : graph && graph.nodes.length > 0 ? (
            <ReactFlow
              nodes={nodes}
              edges={edges}
              nodeTypes={nodeTypes}
              fitView
              fitViewOptions={{ padding: 0.25, minZoom: 0.15, maxZoom: 1.2 }}
              minZoom={0.08}
              maxZoom={2}
              onlyRenderVisibleElements
              nodesConnectable={false}
              onNodeClick={(_, clickedNode) => {
                const original = graph.nodes.find(
                  (node) => node.id === clickedNode.id,
                )

                if (original) {
                  setSelectedItem(original)
                }
              }}
              onEdgeClick={(_, clickedEdge) => {
                const original = graph.edges.find(
                  (edge) => edge.id === clickedEdge.id,
                )

                if (original) {
                  setSelectedItem(original)
                }
              }}
              onPaneClick={() => setSelectedItem(null)}
              proOptions={{ hideAttribution: true }}
            >
              <Background
                color="#26364d"
                gap={28}
                size={1}
              />

              <Controls
                className="!overflow-hidden !rounded-lg !border !border-slate-700 !bg-[#111d30] [&>button]:!border-slate-700 [&>button]:!bg-[#111d30] [&>button]:!fill-slate-300"
              />

              <MiniMap
                nodeColor={(node) => {
                  if (node.type === 'documentNode') return '#2dd4bf'

                  const category = String(
                    (node.data as FlowNodeData).category,
                  ).toLowerCase()

                  const colors: Record<string, string> = {
                    ip: '#fb923c',
                    hostname: '#c084fc',
                    url: '#22d3ee',
                    sha256: '#fb7185',
                    sha1: '#fbbf24',
                    md5: '#818cf8',
                  }

                  return colors[category] ?? '#38bdf8'
                }}
                maskColor="rgba(8, 13, 24, 0.78)"
                className="!border !border-slate-700 !bg-[#111d30]"
              />
            </ReactFlow>
          ) : (
            <div className="flex h-full items-center justify-center px-6 text-center text-sm text-slate-400">
              No graph entities were returned for this document.
            </div>
          )}

          {/* Selected node / edge details */}

          {selectedItem && !loading && !error && (
            <GraphDetailsPanel
              item={selectedItem}
              onClose={() => setSelectedItem(null)}
            />
          )}
        </div>

        {/* Legend */}

        <div className="flex flex-wrap gap-x-5 gap-y-3 border-t border-slate-800 px-5 py-3">
          {[
            ['#2dd4bf', 'Source document'],
            ['#fb923c', 'IP address'],
            ['#c084fc', 'Domain'],
            ['#22d3ee', 'URL'],
            ['#fb7185', 'SHA-256'],
            ['#fbbf24', 'SHA-1'],
            ['#818cf8', 'MD5'],
            ...Object.values(RELATIONSHIP_STYLES).map((style) => [
              style.color,
              style.label,
            ]),
          ].map(([color, label]) => (
            <div
              key={label}
              className="flex items-center gap-2 text-[10px] text-slate-400"
            >
              <span
                className="h-2 w-2 rounded-full"
                style={{ backgroundColor: color }}
              />
              {label}
            </div>
          ))}
        </div>

        {/* Disclaimer */}

        <footer className="border-t border-slate-800 bg-[#101a2b] px-5 py-3">
          <div className="flex items-start gap-2">
            <Shield
              size={15}
              className="mt-0.5 shrink-0 text-teal-300"
            />

            <p className="text-[11px] leading-5 text-slate-500">
              Extracted indicators represent evidence found in this report.
              Metadata overlaps indicate shared reporting attributes, not
              confirmed attribution, common ownership, or shared infrastructure.
              Explicit relationships represent connections extracted from
              document evidence.
            </p>
          </div>
        </footer>
      </section>
    </div>
  )
}

// --------------------------------------------------
// Main Documents page
// --------------------------------------------------

export default function Documents() {
  const [items, setItems] = useState<UploadedDocument[]>([])
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)

  const [selectedDocument, setSelectedDocument] =
    useState<UploadedDocument | null>(null)

  const [documentGraph, setDocumentGraph] =
    useState<DocumentGraphResponse | null>(null)

  const [graphLoading, setGraphLoading] = useState(false)
  const [graphError, setGraphError] = useState('')

  const inputRef = useRef<HTMLInputElement>(null)

  // ------------------------------------------------
  // Load uploaded documents
  // ------------------------------------------------

  const load = useCallback(async () => {
    try {
      const { data } = await api.get('/api/documents/')
      setItems(data.documents ?? [])
      setError('')
    } catch {
      setError(
        'Could not load uploaded documents. Check that the backend is running.',
      )
    }
  }, [])

  useEffect(() => {
    void load()
  }, [load])

  // ------------------------------------------------
  // Load document-specific graph
  // ------------------------------------------------

  const openDocumentGraph = async (document: UploadedDocument) => {
    setSelectedDocument(document)
    setDocumentGraph(null)
    setGraphError('')
    setGraphLoading(true)

    try {
      const graph = await apiService.documentGraph(document.id)
      setDocumentGraph(graph)
    } catch (err: unknown) {
      const responseError = (
        err as {
          response?: {
            status?: number
            data?: { detail?: string }
          }
          message?: string
        }
      )

      setGraphError(
        responseError.response?.data?.detail ||
          (responseError.response?.status
            ? `The backend returned HTTP ${responseError.response.status}.`
            : responseError.message) ||
          'Could not reach the backend. Check that the backend is running.',
      )
    } finally {
      setGraphLoading(false)
    }
  }

  // ------------------------------------------------
  // Upload document
  // ------------------------------------------------

  const upload = async (file?: File) => {
    if (!file) return

    setBusy(true)
    setError('')
    setMessage('Uploading and indexing document…')

    const body = new FormData()
    body.append('file', file)

    try {
      const { data } = await api.post('/api/documents/upload', body, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 180000,
      })

      if (data.duplicate) {
        setMessage(
          `Duplicate detected. Existing document #${data.document.id} was kept.`,
        )
      } else if (data.indexing_error) {
        setMessage(
          `Document #${data.document_id} saved, but indexing failed: ${data.indexing_error}`,
        )
      } else {
        setMessage(`Successfully uploaded and indexed ${file.name}.`)
      }

      await load()
    } catch (err: unknown) {
      const detail = (
        err as { response?: { data?: { detail?: string } } }
      )?.response?.data?.detail

      setError(
        detail || 'Upload failed. Check file type, size, and backend logs.',
      )

      setMessage('')
    } finally {
      setBusy(false)

      if (inputRef.current) {
        inputRef.current.value = ''
      }
    }
  }

  // ------------------------------------------------
  // Render page
  // ------------------------------------------------

  return (
    <section className="space-y-6">

      {/* Page heading */}

      <div>
        <p className="text-sm font-medium text-teal-300">
          Knowledge base
        </p>

        <h1 className="mt-1 text-3xl font-bold text-white">
          Document Upload
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          Add PDF, DOCX, and TXT intelligence reports to the searchable RAG
          knowledge base.
        </p>
      </div>

      {/* Upload area */}

      <div
        onDragOver={(event) => {
          event.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(event) => {
          event.preventDefault()
          setDragging(false)
          void upload(event.dataTransfer.files?.[0])
        }}
        className={`rounded-2xl border-2 border-dashed p-10 text-center transition ${
          dragging
            ? 'border-teal-300 bg-teal-400/10'
            : 'border-slate-700 bg-[#101a2b]'
        }`}
      >
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-teal-400/10">
          <UploadCloud className="text-teal-300" size={28} />
        </div>

        <h2 className="mt-4 text-lg font-semibold text-white">
          Drag and drop a document
        </h2>

        <p className="mt-2 text-sm text-slate-400">
          PDF, DOCX or TXT · Maximum 25 MB
        </p>

        <button
          type="button"
          disabled={busy}
          onClick={() => inputRef.current?.click()}
          className="mt-5 rounded-lg bg-teal-400 px-5 py-2.5 text-sm font-semibold text-slate-950 disabled:opacity-50"
        >
          {busy ? 'Processing…' : 'Choose file'}
        </button>

        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx,.txt,application/pdf,text/plain"
          className="hidden"
          onChange={(event) => void upload(event.target.files?.[0])}
        />
      </div>

      {/* Upload feedback */}

      {message && (
        <div className="flex items-start gap-2 rounded-lg border border-teal-400/20 bg-teal-400/5 p-4 text-sm text-teal-200">
          <CheckCircle2 size={18} />
          <span className="break-all">{message}</span>
        </div>
      )}

      {error && (
        <div className="flex items-start gap-2 rounded-lg border border-rose-400/20 bg-rose-400/5 p-4 text-sm text-rose-200">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      {/* Uploaded documents */}

      <div className="rounded-xl border border-slate-800 bg-[#101a2b]">
        <div className="flex items-center justify-between border-b border-slate-800 p-5">
          <div>
            <h2 className="font-semibold text-white">
              Uploaded documents
            </h2>

            <p className="mt-1 text-xs text-slate-500">
              {items.length} user-uploaded documents
            </p>
          </div>

          <button
            type="button"
            onClick={() => void load()}
            className="flex items-center gap-2 text-xs text-teal-300"
          >
            <RefreshCw size={14} />
            Refresh
          </button>
        </div>

        {items.length === 0 ? (
          <p className="p-8 text-center text-sm text-slate-500">
            No uploaded documents yet.
          </p>
        ) : (
          <div className="divide-y divide-slate-800">
            {items.map((item) => (
              <div
                key={item.id}
                className="flex flex-wrap items-center justify-between gap-4 p-4"
              >
                <div className="flex min-w-0 flex-1 items-center gap-3">
                  <FileText className="shrink-0 text-teal-300" />

                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-white">
                      {item.original_filename}
                    </p>

                    <p className="mt-1 text-xs text-slate-500">
                      ID #{item.id} · {item.file_type.toUpperCase()} ·{' '}
                      {item.created_at
                        ? new Date(item.created_at).toLocaleString()
                        : 'Date unavailable'}
                    </p>
                  </div>
                </div>

                <div className="flex shrink-0 items-center gap-3">
                  <span
                    className={`rounded-full px-2.5 py-1 text-xs ${
                      item.status === 'indexed'
                        ? 'bg-teal-400/10 text-teal-300'
                        : 'bg-amber-400/10 text-amber-300'
                    }`}
                  >
                    {item.status}
                  </span>

                  <button
                    type="button"
                    onClick={() => void openDocumentGraph(item)}
                    disabled={
                      graphLoading &&
                      selectedDocument?.id === item.id
                    }
                    className="flex items-center gap-2 rounded-lg border border-teal-400/30 bg-teal-400/5 px-3 py-2 text-xs font-medium text-teal-300 transition hover:bg-teal-400/10 disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    {graphLoading &&
                    selectedDocument?.id === item.id ? (
                      <Loader2 size={14} className="animate-spin" />
                    ) : (
                      <Eye size={14} />
                    )}

                    View Graph
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Document graph modal */}

      {selectedDocument && (
        <DocumentGraphModal
          document={selectedDocument}
          graph={documentGraph}
          loading={graphLoading}
          error={graphError}
          onClose={() => {
            setSelectedDocument(null)
            setDocumentGraph(null)
            setGraphError('')
          }}
          onRetry={() => void openDocumentGraph(selectedDocument)}
        />
      )}
    </section>
  )
}
