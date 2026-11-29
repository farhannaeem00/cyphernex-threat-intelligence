
import {
  Component,
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from 'react'
import { isAxiosError } from 'axios'
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  Handle,
  Position,
  MarkerType,
  type Node,
  type Edge,
  type NodeProps,
} from '@xyflow/react'
import {
  Database,
  Globe,
  Network,
  Server,
  RefreshCw,
  X,
  Fingerprint,
  Link2,
  Search,
  FileText,
  Activity,
  Shield,
  Crosshair,
} from 'lucide-react'

import { apiService } from '../../../services/api'
import type {
  GraphNode,
  GraphEdge,
  GraphResponse,
} from '../../../services/api'

// ==================================================
// Types
// ==================================================

type GraphNodeData = {
  label: string
  category: string
  subtitle: string
}

type Point = {
  x: number
  y: number
}

type EdgeStyle = {
  stroke: string
  label: string
  dashed: boolean
}

// ==================================================
// Circular document node
// ==================================================

function DocumentNode({
  data,
  selected,
}: NodeProps<Node<GraphNodeData>>) {
  return (
    <div className="group relative flex h-[136px] w-[160px] flex-col items-center">
      <Handle
        type="target"
        position={Position.Left}
        style={{ top: 42 }}
        className="!h-2 !w-2 !border-0 !bg-teal-300"
      />

      <div
        className={`relative flex h-[84px] w-[84px] shrink-0 items-center justify-center rounded-full border transition-all duration-300 ${
          selected
            ? 'scale-110 border-teal-200 bg-teal-400/20 shadow-[0_0_35px_rgba(45,212,191,0.5)]'
            : 'border-teal-400/70 bg-[#102d35] shadow-[0_0_22px_rgba(20,184,166,0.15)] group-hover:scale-105 group-hover:border-teal-200 group-hover:shadow-[0_0_30px_rgba(45,212,191,0.35)]'
        }`}
      >
        <div className="absolute inset-[6px] rounded-full border border-teal-300/20" />

        <div className="flex h-12 w-12 items-center justify-center rounded-full bg-teal-400/10">
          <Database size={25} className="text-teal-300" />
        </div>

        <span className="absolute -right-1 -top-1 h-3.5 w-3.5 rounded-full border-2 border-[#0b1220] bg-teal-300 shadow-[0_0_10px_rgba(45,212,191,0.7)]" />
      </div>

      <div className="mt-2 w-full px-1 text-center">
        <p className="text-[9px] font-bold uppercase tracking-[0.16em] text-teal-300">
          Document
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
        style={{ top: 42 }}
        className="!h-2 !w-2 !border-0 !bg-teal-300"
      />
    </div>
  )
}

// ==================================================
// Circular indicator node
// ==================================================

function IndicatorNode({
  data,
  selected,
}: NodeProps<Node<GraphNodeData>>) {
  const category = data.category.toLowerCase()

  const config = {
    ip: {
      icon: Server,
      color: '#fb923c',
      background: '#3b2419',
      border: 'rgba(251,146,60,0.7)',
      label: 'IP ADDRESS',
    },
    hostname: {
      icon: Globe,
      color: '#c084fc',
      background: '#302044',
      border: 'rgba(192,132,252,0.7)',
      label: 'DOMAIN',
    },
    url: {
      icon: Link2,
      color: '#22d3ee',
      background: '#12313a',
      border: 'rgba(34,211,238,0.7)',
      label: 'URL',
    },
    sha256: {
      icon: Fingerprint,
      color: '#fb7185',
      background: '#3b1e2b',
      border: 'rgba(251,113,133,0.7)',
      label: 'SHA-256',
    },
    sha1: {
      icon: Fingerprint,
      color: '#fbbf24',
      background: '#392f18',
      border: 'rgba(251,191,36,0.7)',
      label: 'SHA-1',
    },
    md5: {
      icon: Fingerprint,
      color: '#818cf8',
      background: '#222449',
      border: 'rgba(129,140,248,0.7)',
      label: 'MD5',
    },
  }[category] ?? {
    icon: Network,
    color: '#7dd3fc',
    background: '#183044',
    border: 'rgba(125,211,252,0.7)',
    label: category.toUpperCase(),
  }

  const Icon = config.icon

  return (
    <div className="group relative flex h-[136px] w-[160px] flex-col items-center">
      <Handle
        type="target"
        position={Position.Left}
        style={{ top: 38 }}
        className="!h-2 !w-2 !border-0 !bg-slate-300"
      />

      <div
        className={`relative flex h-[76px] w-[76px] shrink-0 items-center justify-center rounded-full border transition-all duration-300 ${
          selected
            ? 'scale-110 shadow-[0_0_35px_rgba(255,255,255,0.22)]'
            : 'group-hover:scale-105 group-hover:shadow-[0_0_25px_rgba(255,255,255,0.15)]'
        }`}
        style={{
          borderColor: config.border,
          backgroundColor: config.background,
          boxShadow: selected
            ? `0 0 0 5px ${config.color}20, 0 0 30px ${config.color}55`
            : `0 0 18px ${config.color}20`,
        }}
      >
        <div
          className="absolute inset-[5px] rounded-full border"
          style={{ borderColor: `${config.color}35` }}
        />

        <Icon
          size={25}
          strokeWidth={1.7}
          style={{ color: config.color }}
        />

        <span
          className="absolute -right-1 -top-1 h-3 w-3 rounded-full border-2 border-[#0b1220]"
          style={{
            backgroundColor: config.color,
            boxShadow: `0 0 10px ${config.color}`,
          }}
        />
      </div>

      <div className="mt-2 w-full px-1 text-center">
        <p
          className="text-[9px] font-bold uppercase tracking-[0.14em]"
          style={{ color: config.color }}
        >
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
        style={{ top: 38 }}
        className="!h-2 !w-2 !border-0 !bg-slate-300"
      />
    </div>
  )
}

const nodeTypes = {
  documentNode: DocumentNode,
  indicatorNode: IndicatorNode,
}

// ==================================================
// Relationship styling
// ==================================================

const RELATIONSHIP_STYLES: Record<string, EdgeStyle> = {
  contains_indicator: {
    stroke: '#64748b',
    label: 'Contains indicator',
    dashed: false,
  },
  connected_to: {
    stroke: '#2dd4bf',
    label: 'Explicitly connected',
    dashed: false,
  },
  observed_shared_indicator: {
    stroke: '#f472b6',
    label: 'Shared indicator',
    dashed: false,
  },
  observed_shared_tag: {
    stroke: '#f59e0b',
    label: 'Shared tags',
    dashed: true,
  },
  observed_shared_reporter: {
    stroke: '#38bdf8',
    label: 'Shared reporter',
    dashed: true,
  },
  observed_shared_url_path: {
    stroke: '#a78bfa',
    label: 'Shared URL path',
    dashed: true,
  },
  observed_temporal_proximity: {
    stroke: '#34d399',
    label: 'Temporal proximity',
    dashed: true,
  },
}

function humanize(type: string): string {
  const text = type.replaceAll('_', ' ').trim()
  return text
    ? text.charAt(0).toUpperCase() + text.slice(1)
    : 'Relationship'
}

function getEdgeStyle(type: string): EdgeStyle {
  return (
    RELATIONSHIP_STYLES[type] ?? {
      stroke: '#94a3b8',
      label: humanize(type),
      dashed: true,
    }
  )
}

// ==================================================
// Rendering limits
// ==================================================

const DEFAULT_NODE_LIMIT = 150

// ==================================================
// Validate backend response
// ==================================================

function parseGraphResponse(value: unknown): GraphResponse {
  if (typeof value !== 'object' || value === null) {
    throw new Error('The graph response was not a JSON object.')
  }

  const candidate = value as Partial<GraphResponse>

  if (!Array.isArray(candidate.nodes) || !Array.isArray(candidate.edges)) {
    throw new Error(
      'The graph response did not contain "nodes" and "edges" lists.',
    )
  }

  const nodeMap = new Map<string, GraphNode>()

  for (const raw of candidate.nodes as GraphNode[]) {
    if (
      raw &&
      typeof raw.id === 'string' &&
      (raw.type === 'document' || raw.type === 'indicator') &&
      !nodeMap.has(raw.id)
    ) {
      nodeMap.set(raw.id, {
        ...raw,
        label: String(raw.label ?? raw.id),
      })
    }
  }

  const edgeMap = new Map<string, GraphEdge>()

  for (const raw of candidate.edges as GraphEdge[]) {
    if (
      raw &&
      typeof raw.id === 'string' &&
      nodeMap.has(raw.source) &&
      nodeMap.has(raw.target) &&
      !edgeMap.has(raw.id)
    ) {
      edgeMap.set(raw.id, {
        ...raw,
        relationship_type: String(
          raw.relationship_type ?? 'relationship',
        ),
        description: raw.description ?? '',
      })
    }
  }

  const nodes = [...nodeMap.values()]
  const edges = [...edgeMap.values()]

  const documentCount = nodes.filter(
    (node) => node.type === 'document',
  ).length

  const stats =
    candidate.stats && typeof candidate.stats === 'object'
      ? candidate.stats
      : {
          document_nodes: documentCount,
          indicator_nodes: nodes.length - documentCount,
          document_indicator_relationships: edges.filter(
            (edge) => edge.relationship_type === 'contains_indicator',
          ).length,
          discovered_relationships: edges.filter(
            (edge) => edge.relationship_type !== 'contains_indicator',
          ).length,
          relationships: edges.length,
        }

  return { nodes, edges, stats }
}

function describeError(err: unknown): string {
  if (isAxiosError(err)) {
    if (err.code === 'ECONNABORTED' || err.code === 'ETIMEDOUT') {
      return 'The backend did not answer GET /api/graph/ in time.'
    }

    if (err.response) {
      return `The backend returned HTTP ${err.response.status} for GET /api/graph/.`
    }

    return 'Could not reach the backend at /api/graph/. Check that the backend container is running and healthy.'
  }

  if (err instanceof Error) {
    return err.message
  }

  return 'Unexpected error while loading the threat graph.'
}

// ==================================================
// Select visible nodes
// ==================================================

function selectVisibleNodes(
  graph: GraphResponse,
  limit: number,
): GraphNode[] {
  if (graph.nodes.length <= limit) {
    return graph.nodes
  }

  const degree = new Map<string, number>()
  const neighbours = new Map<string, Set<string>>()

  for (const edge of graph.edges) {
    degree.set(edge.source, (degree.get(edge.source) ?? 0) + 1)
    degree.set(edge.target, (degree.get(edge.target) ?? 0) + 1)

    if (!neighbours.has(edge.source)) {
      neighbours.set(edge.source, new Set())
    }

    if (!neighbours.has(edge.target)) {
      neighbours.set(edge.target, new Set())
    }

    neighbours.get(edge.source)!.add(edge.target)
    neighbours.get(edge.target)!.add(edge.source)
  }

  const byDegree = (a: GraphNode, b: GraphNode) =>
    (degree.get(b.id) ?? 0) - (degree.get(a.id) ?? 0)

  const documents = graph.nodes.filter(
    (node) => node.type === 'document',
  )

  const indicators = graph.nodes.filter(
    (node) => node.type === 'indicator',
  )

  const half = Math.floor(limit / 2)

  let documentBudget = Math.min(documents.length, half)

  const indicatorBudget = Math.min(
    indicators.length,
    limit - documentBudget,
  )

  documentBudget = Math.min(
    documents.length,
    limit - indicatorBudget,
  )

  const chosenDocuments = [...documents]
    .sort(byDegree)
    .slice(0, documentBudget)

  const chosenIds = new Set(
    chosenDocuments.map((node) => node.id),
  )

  const linked = (node: GraphNode) =>
    [...(neighbours.get(node.id) ?? [])].some(
      (id) => chosenIds.has(id),
    )

  const chosenIndicators = [...indicators]
    .sort((a, b) => {
      const difference =
        Number(linked(b)) - Number(linked(a))

      return difference !== 0 ? difference : byDegree(a, b)
    })
    .slice(0, indicatorBudget)

  return [...chosenDocuments, ...chosenIndicators]
}

// ==================================================
// Force-directed graph layout
// ==================================================

function forceDirectedLayout(
  nodes: GraphNode[],
  edges: GraphEdge[],
): Map<string, Point> {
  const count = nodes.length
  const positions = new Map<string, Point>()

  if (count === 0) return positions

  if (count === 1) {
    positions.set(nodes[0].id, { x: 0, y: 0 })
    return positions
  }

  const goldenAngle = Math.PI * (3 - Math.sqrt(5))
  const radius = 110 + Math.sqrt(count) * 31

  nodes.forEach((node, index) => {
    const angle = index * goldenAngle
    const distance = radius * Math.sqrt((index + 1) / count)

    positions.set(node.id, {
      x: Math.cos(angle) * distance,
      y: Math.sin(angle) * distance,
    })
  })

  const validEdges = edges.filter(
    (edge) =>
      positions.has(edge.source) &&
      positions.has(edge.target) &&
      edge.source !== edge.target,
  )

  const iterations = count > 100 ? 75 : 105

  for (let iteration = 0; iteration < iterations; iteration++) {
    const forces = new Map<string, Point>()

    for (const node of nodes) {
      forces.set(node.id, { x: 0, y: 0 })
    }

    // Repulsion: keep unrelated entities apart.
    for (let i = 0; i < count; i++) {
      const a = nodes[i]
      const pa = positions.get(a.id)!

      for (let j = i + 1; j < count; j++) {
        const b = nodes[j]
        const pb = positions.get(b.id)!

        let dx = pa.x - pb.x
        let dy = pa.y - pb.y

        let distanceSquared = dx * dx + dy * dy

        if (distanceSquared < 1) {
          dx += 0.1
          dy += 0.1
          distanceSquared = dx * dx + dy * dy
        }

        const distance = Math.sqrt(distanceSquared)
        const magnitude = Math.min(16, 14500 / distanceSquared)

        const fx = (dx / distance) * magnitude
        const fy = (dy / distance) * magnitude

        forces.get(a.id)!.x += fx
        forces.get(a.id)!.y += fy

        forces.get(b.id)!.x -= fx
        forces.get(b.id)!.y -= fy
      }
    }

    // Attraction: pull connected entities into clusters.
    for (const edge of validEdges) {
      const source = positions.get(edge.source)!
      const target = positions.get(edge.target)!

      const dx = target.x - source.x
      const dy = target.y - source.y
      const distance = Math.sqrt(dx * dx + dy * dy) || 1

      const desiredDistance =
        edge.relationship_type === 'connected_to' ? 205 : 265

      const magnitude = Math.max(
        -9,
        Math.min(9, (distance - desiredDistance) * 0.009),
      )

      const fx = (dx / distance) * magnitude
      const fy = (dy / distance) * magnitude

      forces.get(edge.source)!.x += fx
      forces.get(edge.source)!.y += fy

      forces.get(edge.target)!.x -= fx
      forces.get(edge.target)!.y -= fy
    }

    // Gentle gravity keeps the graph centered.
    const cooling = 1 - iteration / iterations

    for (const node of nodes) {
      const position = positions.get(node.id)!
      const force = forces.get(node.id)!

      force.x -= position.x * 0.0018
      force.y -= position.y * 0.0018

      const magnitude = Math.sqrt(
        force.x * force.x + force.y * force.y,
      )

      const limit = 12 * cooling + 1.2

      if (magnitude > limit) {
        force.x = (force.x / magnitude) * limit
        force.y = (force.y / magnitude) * limit
      }

      position.x += force.x
      position.y += force.y
    }
  }

  // Center all nodes around the origin.
  let centerX = 0
  let centerY = 0

  for (const point of positions.values()) {
    centerX += point.x
    centerY += point.y
  }

  centerX /= count
  centerY /= count

  for (const point of positions.values()) {
    point.x -= centerX
    point.y -= centerY
  }

  return positions
}

// ==================================================
// Build React Flow graph
// ==================================================

function buildGraph(
  visibleNodes: GraphNode[],
  visibleEdges: GraphEdge[],
): {
  nodes: Node<GraphNodeData>[]
  edges: Edge[]
} {
  const positions = forceDirectedLayout(
    visibleNodes,
    visibleEdges,
  )

  const nodes: Node<GraphNodeData>[] = visibleNodes.map((item) => {
    const point = positions.get(item.id) ?? { x: 0, y: 0 }

    return {
      id: item.id,
      type:
        item.type === 'document'
          ? 'documentNode'
          : 'indicatorNode',
      position: {
        x: point.x - 80,
        y: point.y - 68,
      },
      data: {
        label: item.label,
        category:
          item.type === 'document'
            ? 'document'
            : item.indicator_type ?? 'indicator',
        subtitle: item.source ?? item.id,
      },
    }
  })

  const edges: Edge[] = visibleEdges.map((item) => {
    const style = getEdgeStyle(item.relationship_type)
    const explicit = item.relationship_type === 'connected_to'

    return {
      id: item.id,
      source: item.source,
      target: item.target,

      // React Flow's default edge is a smooth Bezier curve.
      type: 'default',

      animated: explicit,

      style: {
        stroke: style.stroke,
        strokeWidth: explicit ? 3 : 1.6,
        strokeDasharray: style.dashed ? '7 6' : undefined,
        opacity: explicit ? 0.95 : 0.62,
      },

      markerEnd: {
        type: MarkerType.ArrowClosed,
        color: style.stroke,
        width: 13,
        height: 13,
      },

      // Labels are shown in the details panel to keep the network clean.
      label: undefined,

      interactionWidth: 18,
    }
  })

  return { nodes, edges }
}

// ==================================================
// Selected item type guard
// ==================================================

function isGraphNode(
  item: GraphNode | GraphEdge,
): item is GraphNode {
  return (
    'type' in item &&
    (item.type === 'document' || item.type === 'indicator')
  )
}

// ==================================================
// Error boundary
// ==================================================

type BoundaryProps = {
  children: ReactNode
  onRetry: () => void
}

type BoundaryState = {
  message: string | null
}

class GraphErrorBoundary extends Component<
  BoundaryProps,
  BoundaryState
> {
  state: BoundaryState = { message: null }

  static getDerivedStateFromError(error: unknown): BoundaryState {
    return {
      message:
        error instanceof Error
          ? error.message
          : String(error),
    }
  }

  componentDidCatch(error: unknown) {
    console.error('Threat graph rendering error:', error)
  }

  render() {
    if (this.state.message !== null) {
      return (
        <div className="flex h-full flex-col items-center justify-center gap-3 px-6 text-center text-sm text-red-300">
          <p>The graph could not be drawn.</p>

          <p className="text-xs text-red-300/70">
            {this.state.message}
          </p>

          <button
            type="button"
            onClick={this.props.onRetry}
            className="rounded-lg border border-red-400/30 px-4 py-2 text-xs hover:bg-red-400/10"
          >
            Try again
          </button>
        </div>
      )
    }

    return this.props.children
  }
}

// ==================================================
// Main Threat Graph
// ==================================================

export default function ThreatGraph() {
  const [graph, setGraph] = useState<GraphResponse | null>(null)
  const [graphVersion, setGraphVersion] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [selectedItem, setSelectedItem] = useState<
    GraphNode | GraphEdge | null
  >(null)

  const [filter, setFilter] = useState('all')
  const [showAll, setShowAll] = useState(false)
  const [search, setSearch] = useState('')

  const requestId = useRef(0)

  // ------------------------------------------------
  // Fetch graph
  // ------------------------------------------------

  const loadGraph = useCallback(async () => {
    const id = ++requestId.current

    setLoading(true)
    setError('')

    try {
      const raw = await apiService.graph()

      if (id !== requestId.current) return

      setGraph(parseGraphResponse(raw))
      setGraphVersion((version) => version + 1)
      setSelectedItem(null)
    } catch (err) {
      if (id !== requestId.current) return

      console.error('Threat graph loading error:', err)
      setError(describeError(err))
    } finally {
      if (id === requestId.current) {
        setLoading(false)
      }
    }
  }, [])

  useEffect(() => {
    void loadGraph()

    return () => {
      requestId.current += 1
    }
  }, [loadGraph])

  // ------------------------------------------------
  // Relationship options
  // ------------------------------------------------

  const relationshipOptions = useMemo(() => {
    const counts = new Map<string, number>()

    for (const edge of graph?.edges ?? []) {
      counts.set(
        edge.relationship_type,
        (counts.get(edge.relationship_type) ?? 0) + 1,
      )
    }

    const known = Object.keys(RELATIONSHIP_STYLES)

    const unknown = [...counts.keys()]
      .filter((type) => !(type in RELATIONSHIP_STYLES))
      .sort()

    return [...known, ...unknown].map((type) => ({
      value: type,
      label: `${getEdgeStyle(type).label} (${counts.get(type) ?? 0})`,
    }))
  }, [graph])

  const activeFilter =
    filter === 'all' ||
    relationshipOptions.some(
      (option) => option.value === filter,
    )
      ? filter
      : 'all'

  // ------------------------------------------------
  // Visible graph
  // ------------------------------------------------

  const view = useMemo(() => {
    if (!graph) {
      return {
        nodes: [] as Node<GraphNodeData>[],
        edges: [] as Edge[],
        hiddenNodes: 0,
      }
    }

    let visibleNodes = showAll
      ? graph.nodes
      : selectVisibleNodes(graph, DEFAULT_NODE_LIMIT)

    const normalizedSearch = search.trim().toLowerCase()

    if (normalizedSearch) {
      const matchingIds = new Set(
        visibleNodes
          .filter((node) =>
            [
              node.label,
              node.id,
              node.type,
              node.indicator_type ?? '',
              node.source ?? '',
            ]
              .join(' ')
              .toLowerCase()
              .includes(normalizedSearch),
          )
          .map((node) => node.id),
      )

      visibleNodes = visibleNodes.filter((node) =>
        matchingIds.has(node.id),
      )
    }

    const visibleIds = new Set(
      visibleNodes.map((node) => node.id),
    )

    const visibleEdges = graph.edges.filter(
      (edge) =>
        visibleIds.has(edge.source) &&
        visibleIds.has(edge.target) &&
        (activeFilter === 'all' ||
          edge.relationship_type === activeFilter),
    )

    const result = buildGraph(visibleNodes, visibleEdges)

    return {
      ...result,
      hiddenNodes:
        graph.nodes.length -
        (showAll
          ? graph.nodes.length
          : Math.min(graph.nodes.length, DEFAULT_NODE_LIMIT)),
    }
  }, [graph, activeFilter, showAll, search])

  const { nodes, edges } = view

  // ------------------------------------------------
  // Selection
  // ------------------------------------------------

  const selectedNode =
    selectedItem !== null && isGraphNode(selectedItem)

  const selectedEdge =
    selectedItem !== null && !isGraphNode(selectedItem)

  // ------------------------------------------------
  // Render
  // ------------------------------------------------

  return (
    <div className="space-y-6">

      {/* Header */}

      <section className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-sm font-medium text-teal-300">
            <Shield size={16} />
            Relationship intelligence
          </div>

          <h1 className="mt-2 text-3xl font-bold tracking-tight text-white">
            Threat Graph
          </h1>

          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">
            Explore interconnected threat intelligence entities,
            infrastructure indicators, and evidence relationships.
          </p>
        </div>

        <button
          type="button"
          onClick={() => void loadGraph()}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg border border-slate-700 bg-[#111d30] px-4 py-2.5 text-sm font-medium text-slate-300 transition hover:border-teal-400/50 hover:text-white disabled:cursor-not-allowed disabled:opacity-50"
        >
          <RefreshCw
            size={15}
            className={loading ? 'animate-spin' : ''}
          />
          Refresh graph
        </button>
      </section>

      {/* Statistics */}

      {graph && (
        <section className="grid grid-cols-2 gap-3 md:grid-cols-4">
          {[
            {
              label: 'Documents',
              value: graph.stats.document_nodes,
              icon: FileText,
              color: 'text-teal-300',
            },
            {
              label: 'Indicators',
              value: graph.stats.indicator_nodes,
              icon: Network,
              color: 'text-sky-300',
            },
            {
              label: 'Discovered links',
              value: graph.stats.discovered_relationships,
              icon: Activity,
              color: 'text-purple-300',
            },
            {
              label: 'Total edges',
              value: graph.stats.relationships,
              icon: Link2,
              color: 'text-orange-300',
            },
          ].map((item) => {
            const Icon = item.icon

            return (
              <div
                key={item.label}
                className="rounded-xl border border-slate-800 bg-[#101a2b] p-4 transition hover:border-slate-700"
              >
                <div className="flex items-center justify-between">
                  <p className="text-xs text-slate-500">
                    {item.label}
                  </p>

                  <Icon size={17} className={item.color} />
                </div>

                <p className="mt-3 text-2xl font-bold tabular-nums text-white">
                  {item.value.toLocaleString()}
                </p>
              </div>
            )
          })}
        </section>
      )}

      {/* Graph explorer */}

      <section className="overflow-hidden rounded-2xl border border-slate-800 bg-[#0b1220] shadow-2xl shadow-black/20">

        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 p-4 md:p-5">
          <div>
            <div className="flex items-center gap-2">
              <div className="rounded-lg bg-teal-400/10 p-2">
                <Network size={18} className="text-teal-300" />
              </div>

              <h2 className="font-semibold text-white">
                Network explorer
              </h2>
            </div>

            <p className="mt-2 text-xs text-slate-500">
              Drag entities, explore connections, and inspect evidence.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <div className="relative">
              <Search
                size={15}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500"
              />

              <input
                type="text"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search indicators..."
                className="w-[190px] rounded-lg border border-slate-700 bg-[#101a2b] py-2 pl-9 pr-3 text-xs text-slate-200 outline-none transition placeholder:text-slate-500 focus:border-teal-400/60"
              />
            </div>

            <select
              value={activeFilter}
              onChange={(event) => {
                setFilter(event.target.value)
                setSelectedItem(null)
              }}
              className="max-w-[220px] rounded-lg border border-slate-700 bg-[#101a2b] px-3 py-2 text-xs text-slate-300 outline-none focus:border-teal-400"
            >
              <option value="all">
                All relationships
              </option>

              {relationshipOptions.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Large graph notice */}

        {graph && !loading && !error &&
          graph.nodes.length > DEFAULT_NODE_LIMIT && (
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 bg-[#101a2b] px-4 py-3 text-xs text-slate-400">
              <p>
                {showAll
                  ? `Showing all ${graph.nodes.length.toLocaleString()} nodes. Large graphs may take longer to render.`
                  : `Showing a limited view of ${graph.nodes.length.toLocaleString()} total nodes.`}
              </p>

              <button
                type="button"
                onClick={() => {
                  setShowAll((value) => !value)
                  setSelectedItem(null)
                }}
                className="rounded-lg border border-slate-700 px-3 py-1.5 text-slate-300 transition hover:border-teal-400/50 hover:text-white"
              >
                {showAll
                  ? `Show top ${DEFAULT_NODE_LIMIT}`
                  : `Show all ${graph.nodes.length.toLocaleString()}`}
              </button>
            </div>
          )}

        {/* Network canvas */}

        <div className="relative h-[720px] bg-[#080e1a]">

          {loading ? (
            <div className="flex h-full items-center justify-center gap-3 text-sm text-slate-400">
              <RefreshCw size={18} className="animate-spin text-teal-300" />
              Loading threat intelligence graph...
            </div>
          ) : error ? (
            <div className="flex h-full flex-col items-center justify-center gap-3 px-6 text-center text-sm text-red-300">
              <p>Unable to load the threat graph.</p>

              <p className="text-xs text-red-300/70">
                {error}
              </p>

              <button
                type="button"
                onClick={() => void loadGraph()}
                className="rounded-lg border border-red-400/30 px-4 py-2 text-xs hover:bg-red-400/10"
              >
                Try again
              </button>
            </div>
          ) : graph && graph.nodes.length > 0 ? (
            nodes.length > 0 ? (
              <GraphErrorBoundary
                key={`${graphVersion}-${showAll}`}
                onRetry={() => void loadGraph()}
              >
                <ReactFlow
                  nodes={nodes}
                  edges={edges}
                  nodeTypes={nodeTypes}
                  fitView
                  fitViewOptions={{ padding: 0.25, maxZoom: 1.1 }}
                  minZoom={0.08}
                  maxZoom={2.5}
                  onlyRenderVisibleElements
                  nodesConnectable={false}
                  edgesReconnectable={false}
                  onNodeClick={(_, node) => {
                    const original = graph.nodes.find(
                      (item) => item.id === node.id,
                    )

                    if (original) {
                      setSelectedItem(original)
                    }
                  }}
                  onEdgeClick={(_, edge) => {
                    const original = graph.edges.find(
                      (item) => item.id === edge.id,
                    )

                    if (original) {
                      setSelectedItem(original)
                    }
                  }}
                  onPaneClick={() => setSelectedItem(null)}
                  proOptions={{ hideAttribution: true }}
                >
                  <Background
                    color="#23344b"
                    gap={30}
                    size={1}
                    variant={'dots' as never}
                  />

                  <Controls
                    className="!overflow-hidden !rounded-lg !border !border-slate-700 !bg-[#111d30] [&>button]:!border-slate-700 [&>button]:!bg-[#111d30] [&>button]:!fill-slate-300"
                  />

                  <MiniMap
                    nodeColor={(node) => {
                      if (node.type === 'documentNode') {
                        return '#2dd4bf'
                      }

                      return '#38bdf8'
                    }}
                    maskColor="rgba(8, 13, 24, 0.82)"
                    className="!border !border-slate-700 !bg-[#111d30]"
                  />
                </ReactFlow>
              </GraphErrorBoundary>
            ) : (
              <div className="flex h-full flex-col items-center justify-center gap-3 text-center text-sm text-slate-400">
                <Search size={28} className="text-slate-600" />
                No graph nodes match your search.

                <button
                  type="button"
                  onClick={() => setSearch('')}
                  className="text-xs text-teal-300 hover:text-teal-200"
                >
                  Clear search
                </button>
              </div>
            )
          ) : (
            <div className="flex h-full items-center justify-center text-sm text-slate-400">
              The backend returned an empty graph.
            </div>
          )}

          {/* Selected entity / relationship panel */}

          {selectedItem && (
            <aside className="absolute right-4 top-4 z-10 max-h-[calc(100%-2rem)] w-[340px] max-w-[calc(100%-2rem)] overflow-y-auto rounded-xl border border-slate-700 bg-[#111d30]/95 p-5 shadow-2xl backdrop-blur-xl">

              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Activity size={15} className="text-teal-300" />

                  <p className="text-xs font-bold uppercase tracking-wider text-teal-300">
                    {selectedNode
                      ? 'Entity details'
                      : 'Relationship details'}
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => setSelectedItem(null)}
                  aria-label="Close details"
                  className="rounded-md p-1 text-slate-400 hover:bg-slate-800 hover:text-white"
                >
                  <X size={17} />
                </button>
              </div>

              {selectedNode && isGraphNode(selectedItem) && (
                <>
                  <h3 className="mt-4 break-words text-sm font-semibold leading-6 text-white">
                    {selectedItem.label}
                  </h3>

                  <div className="mt-3 inline-flex rounded-md border border-slate-700 bg-slate-800/60 px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-teal-300">
                    {selectedItem.type}
                  </div>

                  {selectedItem.type === 'indicator' &&
                    selectedItem.indicator_type && (
                      <p className="mt-3 text-xs text-slate-400">
                        Category: {selectedItem.indicator_type}
                      </p>
                    )}

                  {selectedItem.type === 'document' &&
                    selectedItem.source && (
                      <p className="mt-3 text-xs text-slate-400">
                        Source: {selectedItem.source}
                      </p>
                    )}

                  <div className="mt-4 border-t border-slate-700 pt-3">
                    <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                      Internal identifier
                    </p>

                    <p className="mt-2 break-all font-mono text-[11px] leading-5 text-slate-400">
                      {selectedItem.id}
                    </p>
                  </div>
                </>
              )}

              {selectedEdge && !isGraphNode(selectedItem) && (
                <>
                  <h3 className="mt-4 text-sm font-semibold text-white">
                    {getEdgeStyle(selectedItem.relationship_type).label}
                  </h3>

                  <div
                    className="mt-3 h-1 w-12 rounded-full"
                    style={{
                      backgroundColor: getEdgeStyle(
                        selectedItem.relationship_type,
                      ).stroke,
                    }}
                  />

                  <p className="mt-4 text-xs leading-6 text-slate-300">
                    {selectedItem.description ||
                      'No description provided.'}
                  </p>

                  <div className="mt-4 space-y-3 border-t border-slate-700 pt-3 text-xs">
                    <div>
                      <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                        Source node
                      </p>

                      <p className="mt-1 break-all font-mono text-slate-300">
                        {selectedItem.source}
                      </p>
                    </div>

                    <div>
                      <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                        Target node
                      </p>

                      <p className="mt-1 break-all font-mono text-slate-300">
                        {selectedItem.target}
                      </p>
                    </div>

                    <div>
                      <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                        Confidence
                      </p>

                      <p className="mt-1 text-slate-300">
                        {selectedItem.confidence == null
                          ? 'Not provided'
                          : selectedItem.confidence}
                      </p>
                    </div>
                  </div>
                </>
              )}
            </aside>
          )}

          {/* Canvas hint */}

          {!loading && !error && nodes.length > 0 && (
            <div className="pointer-events-none absolute bottom-4 left-4 flex items-center gap-2 rounded-lg border border-slate-800 bg-[#101a2b]/90 px-3 py-2 text-[10px] text-slate-500">
              <Crosshair size={12} />
              Drag to explore · Scroll to zoom · Select an entity for details
            </div>
          )}
        </div>

        {/* Legend */}

        <div className="flex flex-wrap gap-x-5 gap-y-3 border-t border-slate-800 px-5 py-4">
          {[
            ['#2dd4bf', 'Source document'],
            ['#fb923c', 'IP address'],
            ['#c084fc', 'Domain'],
            ['#22d3ee', 'URL'],
            ['#fb7185', 'SHA-256'],
            ['#fbbf24', 'SHA-1'],
            ['#818cf8', 'MD5'],
          ].map(([color, label]) => (
            <div
              key={label}
              className="flex items-center gap-2 text-[11px] text-slate-400"
            >
              <span
                className="h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: color }}
              />
              {label}
            </div>
          ))}
        </div>

        <div className="flex flex-wrap gap-x-5 gap-y-3 border-t border-slate-800/70 px-5 py-3">
          {Object.values(RELATIONSHIP_STYLES).map((style) => (
            <div
              key={style.label}
              className="flex items-center gap-2 text-[10px] text-slate-500"
            >
              <span
                className="block w-6 border-t-2"
                style={{
                  borderColor: style.stroke,
                  borderStyle: style.dashed ? 'dashed' : 'solid',
                }}
              />
              {style.label}
            </div>
          ))}
        </div>
      </section>

      {/* Evidence disclaimer */}

      <div className="flex items-start gap-3 rounded-xl border border-slate-800 bg-[#101a2b] p-4">
        <Shield size={17} className="mt-0.5 shrink-0 text-teal-300" />

        <p className="text-xs leading-6 text-slate-400">
          Metadata overlaps indicate shared reporting attributes, not
          confirmed attribution, common ownership, or shared
          infrastructure. Explicit textual relationships represent
          relationships extracted from document evidence. Confidence
          is displayed only when provided by the backend.
        </p>
      </div>
    </div>
  )
}
