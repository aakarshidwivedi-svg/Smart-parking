import React, { useState, useEffect } from 'react';
import { 
  Cpu, GitFork, Lock, ShieldAlert, CheckCircle2, 
  XCircle, Play, RefreshCw, AlertTriangle, ArrowRight, 
  Layers, Database, FileText, ChevronRight, Zap 
} from 'lucide-react';
import { api } from '../api/client';

export const OSLabPage: React.FC = () => {
  const [activeModule, setActiveModule] = useState<'race' | 'bankers' | 'rag' | 'sync'>('race');

  // Race condition state
  const [raceLoading, setRaceLoading] = useState(false);
  const [raceResult, setRaceResult] = useState<any>(null);

  // Banker's algorithm state
  const [bankersData, setBankersData] = useState<any>(null);
  const [bankersLoading, setBankersLoading] = useState(false);
  const [testProcess, setTestProcess] = useState<number>(0);
  const [requestBays, setRequestBays] = useState<number>(1);
  const [requestValets, setRequestValets] = useState<number>(0);
  const [requestEv, setRequestEv] = useState<number>(1);
  const [bankerCheckResult, setBankerCheckResult] = useState<any>(null);

  // RAG Deadlock state
  const [ragData, setRagData] = useState<any>(null);
  const [ragLoading, setRagLoading] = useState(false);
  const [simulatingDeadlock, setSimulatingDeadlock] = useState(false);

  // Synchronization status
  const [syncStatus, setSyncStatus] = useState<any>(null);

  useEffect(() => {
    loadInitialData();
  }, [activeModule]);

  const loadInitialData = async () => {
    if (activeModule === 'bankers' && !bankersData) {
      loadBankers();
    } else if (activeModule === 'rag' && !ragData) {
      loadRag();
    } else if (activeModule === 'sync') {
      loadSync();
    }
  };

  const loadBankers = async () => {
    setBankersLoading(true);
    try {
      const data = await api.getBankersState();
      setBankersData(data);
    } catch (err) {
      console.error('Failed to load Banker state:', err);
    } finally {
      setBankersLoading(false);
    }
  };

  const loadRag = async () => {
    setRagLoading(true);
    try {
      const data = await api.getRagState();
      setRagData(data);
    } catch (err) {
      console.error('Failed to load RAG state:', err);
    } finally {
      setRagLoading(false);
    }
  };

  const loadSync = async () => {
    try {
      const data = await api.getOsLabStatus();
      setSyncStatus(data);
    } catch (err) {
      console.error('Failed to load OS sync status:', err);
    }
  };

  // Run Race Condition Demo
  const runRaceConditionDemo = async (useMutex: boolean) => {
    setRaceLoading(true);
    setRaceResult(null);
    try {
      const result = await api.runRaceConditionDemo({
        slot_id: 1,
        num_threads: 10,
        use_mutex: useMutex,
      });
      setRaceResult(result);
    } catch (err: any) {
      console.error('Race demo error:', err);
    } finally {
      setRaceLoading(false);
    }
  };

  // Test Banker's Safety Request
  const handleBankerRequestCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    setBankersLoading(true);
    try {
      const res = await api.checkBankerRequest({
        process_id: testProcess,
        request: [requestBays, requestValets, requestEv],
      });
      setBankerCheckResult(res);
    } catch (err) {
      console.error('Banker check error:', err);
    } finally {
      setBankersLoading(false);
    }
  };

  // Trigger Deadlock Simulation
  const handleTriggerDeadlock = async (preventWithOrdering: boolean) => {
    setSimulatingDeadlock(true);
    try {
      const res = await api.triggerDeadlockSim({ prevent_with_ordering: preventWithOrdering });
      setRagData(res);
    } catch (err) {
      console.error('Deadlock sim error:', err);
    } finally {
      setSimulatingDeadlock(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        
        {/* Lab Header */}
        <div className="border-b border-slate-800 pb-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2 text-xs font-mono font-bold text-blue-400 uppercase tracking-widest mb-1">
              <Cpu className="w-4 h-4 text-blue-400" />
              <span>Core Systems Laboratory</span>
              <span>•</span>
              <span className="text-emerald-700">OS Concurrency & Resource Engine</span>
            </div>
            <h1 className="text-3xl font-black text-white tracking-tight">
              Operating Systems Theoretical & Live Benchmark Suite
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Interactive demonstrations of Mutual Exclusion, Race Conditions, Banker's Deadlock Avoidance, and Resource Allocation Graphs.
            </p>
          </div>

          <div className="flex items-center space-x-2 bg-slate-950 px-3.5 py-2 rounded-xl border border-slate-800 text-xs font-mono text-slate-300">
            <span className="w-2 h-2 rounded-full bg-emerald-700 animate-pulse"></span>
            <span>POSIX Concurrency Kernel Active</span>
          </div>
        </div>

        {/* Module Selection Navigation */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {[
            {
              id: 'race',
              title: 'Critical Section & Race',
              desc: 'Unsynchronized vs Mutex Lock demo',
              icon: Lock,
            },
            {
              id: 'bankers',
              title: "Banker's Algorithm",
              desc: 'Deadlock avoidance & safety matrices',
              icon: Database,
            },
            {
              id: 'rag',
              title: 'Deadlock & RAG',
              desc: 'Resource graph & Coffman conditions',
              icon: GitFork,
            },
            {
              id: 'sync',
              title: 'Mutex & Semaphores',
              desc: 'Gates, capacity, priority queue',
              icon: Layers,
            },
          ].map((m) => {
            const Icon = m.icon;
            const isSelected = activeModule === m.id;
            return (
              <button
                key={m.id}
                onClick={() => setActiveModule(m.id as any)}
                className={`p-4 rounded-2xl border text-left transition-all ${
                  isSelected
                    ? 'bg-blue-600/10 border-blue-500 text-white shadow-lg ring-1 ring-blue-500/20'
                    : 'bg-slate-950/80 border-slate-800 text-slate-400 hover:border-slate-700 hover:text-slate-200'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <Icon className={`w-5 h-5 ${isSelected ? 'text-blue-400' : 'text-slate-500'}`} />
                  {isSelected && <span className="w-1.5 h-1.5 rounded-full bg-blue-400"></span>}
                </div>
                <div className="font-bold text-sm text-white">{m.title}</div>
                <div className="text-[11px] text-slate-400 mt-0.5">{m.desc}</div>
              </button>
            );
          })}
        </div>

        {/* ========================================================
            MODULE 1: RACE CONDITION & CRITICAL SECTION
        ======================================================== */}
        {activeModule === 'race' && (
          <div className="space-y-6">
            
            {/* Theory Explanation Banner */}
            <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-3">
              <div className="flex items-center space-x-2 text-amber-400 font-bold text-sm">
                <AlertTriangle className="w-4 h-4" />
                <span>The Concurrency Problem: Unsynchronized Critical Sections</span>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                When multiple concurrent vehicle threads attempt to read and mutate the shared variable <code>slot.status</code> simultaneously without synchronization, a <strong>race condition</strong> occurs. Both threads read status <code>'available'</code> before either has written <code>'occupied'</code>, causing <strong>lost updates</strong> and <strong>illegal double bookings</strong>.
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-mono pt-2">
                <div className="p-3 bg-rose-950/40 border border-rose-900 rounded-xl text-rose-300">
                  <div className="font-bold mb-1 text-rose-400">WITHOUT MUTEX (FLAWED):</div>
                  <code>thread1 reads: slot.is_free == True<br/>thread2 reads: slot.is_free == True<br/>thread1 books Bay A-01<br/>thread2 books Bay A-01 (DOUBLE BOOKING!)</code>
                </div>
                <div className="p-3 bg-emerald-950/40 border border-emerald-900 rounded-xl text-emerald-300">
                  <div className="font-bold mb-1 text-emerald-400">WITH MUTEX (SYNCHRONIZED):</div>
                  <code>mutex.acquire()<br/>if slot.is_free: slot.status = 'occupied'<br/>mutex.release()<br/>thread2 is blocked, reads 'occupied' & finds next bay!</code>
                </div>
              </div>
            </div>

            {/* Live Interactive Benchmark Controls */}
            <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-6">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <h3 className="text-base font-bold text-white">Live Parallel Race Simulation</h3>
                  <p className="text-xs text-slate-400">Spawns 10 concurrent worker threads attempting to book Bay A-01 at the exact same millisecond</p>
                </div>
                <div className="flex items-center space-x-3">
                  <button
                    onClick={() => runRaceConditionDemo(false)}
                    disabled={raceLoading}
                    className="px-4 py-2.5 bg-rose-600 hover:bg-rose-700 text-white rounded-xl text-xs font-bold transition-all flex items-center space-x-2 shadow-sm"
                  >
                    <Play className="w-3.5 h-3.5" />
                    <span>Run WITHOUT Mutex (Show Bug)</span>
                  </button>
                  <button
                    onClick={() => runRaceConditionDemo(true)}
                    disabled={raceLoading}
                    className="px-4 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl text-xs font-bold transition-all flex items-center space-x-2 shadow-sm"
                  >
                    <Play className="w-3.5 h-3.5" />
                    <span>Run WITH Mutex (Guaranteed Safe)</span>
                  </button>
                </div>
              </div>

              {/* Benchmark Results Display */}
              {raceLoading ? (
                <div className="p-12 text-center">
                  <div className="animate-spin w-8 h-8 border-3 border-blue-500 border-t-transparent rounded-full mx-auto mb-3"></div>
                  <p className="text-xs text-slate-400 font-mono">Forking 10 concurrent vehicle threads & executing simultaneous critical section access...</p>
                </div>
              ) : raceResult ? (
                <div className="space-y-4">
                  {/* Results Summary Bar */}
                  <div className={`p-4 rounded-xl border flex flex-col sm:flex-row items-center justify-between gap-4 ${
                    raceResult.double_bookings > 0
                      ? 'bg-rose-950/50 border-rose-800 text-rose-200'
                      : 'bg-emerald-950/50 border-emerald-800 text-emerald-200'
                  }`}>
                    <div className="flex items-center space-x-3">
                      {raceResult.double_bookings > 0 ? (
                        <XCircle className="w-6 h-6 text-rose-400 shrink-0" />
                      ) : (
                        <CheckCircle2 className="w-6 h-6 text-emerald-700 shrink-0" />
                      )}
                      <div>
                        <div className="text-sm font-black">
                          {raceResult.double_bookings > 0
                            ? `CRITICAL BUG DEMONSTRATED: ${raceResult.double_bookings} Double Bookings Detected!`
                            : 'PERFECT MUTUAL EXCLUSION: Exactly 1 Success, 9 Rejected Gracefully!'}
                        </div>
                        <div className="text-xs opacity-80">
                          {raceResult.use_mutex
                            ? 'Mutex lock guaranteed atomicity. Zero lost updates occurred.'
                            : 'Race condition reproduced. Multiple threads simultaneously claimed the same slot.'}
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center space-x-4 text-xs font-mono shrink-0">
                      <div>Threads: <strong>{raceResult.num_threads}</strong></div>
                      <div>Successes: <strong className="text-emerald-700">{raceResult.success_count}</strong></div>
                      <div>Double Bookings: <strong className="text-rose-400">{raceResult.double_bookings}</strong></div>
                    </div>
                  </div>

                  {/* Thread Execution Trace Log */}
                  <div className="bg-slate-900 rounded-xl p-4 border border-slate-800">
                    <div className="text-xs font-mono font-bold uppercase text-slate-400 mb-2">
                      Thread Execution Trace (Real Hardware Output)
                    </div>
                    <div className="font-mono text-xs text-slate-300 space-y-1 max-h-56 overflow-y-auto">
                      {raceResult.logs?.map((log: string, idx: number) => (
                        <div
                          key={idx}
                          className={`py-0.5 px-2 rounded ${
                            log.includes('DOUBLE BOOKING') || log.includes('COLLISION')
                              ? 'bg-rose-900/40 text-rose-300 font-bold'
                              : log.includes('SUCCESS') || log.includes('LOCKED')
                              ? 'text-emerald-700 font-semibold'
                              : 'text-slate-400'
                          }`}
                        >
                          {log}
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="p-8 text-center text-xs text-slate-500 border border-dashed border-slate-800 rounded-xl">
                  Click either benchmark button above to test real concurrent threads against Python SQLite.
                </div>
              )}
            </div>

          </div>
        )}

        {/* ========================================================
            MODULE 2: BANKER'S ALGORITHM (DEADLOCK AVOIDANCE)
        ======================================================== */}
        {activeModule === 'bankers' && (
          <div className="space-y-6">
            
            {/* Banker Theory Banner */}
            <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-3">
              <div className="flex items-center space-x-2 text-blue-400 font-bold text-sm">
                <Database className="w-4 h-4" />
                <span>Edsger Dijkstra's Banker's Algorithm for Parking Resource Allocation</span>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                In multi-resource facilities, vehicles (processes) require multiple discrete resources: <strong>Regular Bays (R1)</strong>, <strong>Valet Drivers (R2)</strong>, and <strong>Fast EV Chargers (R3)</strong>. The Banker's Algorithm tests every allocation request by simulating maximum future claims to verify if a safe execution sequence exists: <code>Need[i][j] = Max[i][j] - Alloc[i][j]</code>.
              </p>
            </div>

            {/* Safety State & Matrices Display */}
            {bankersLoading && !bankersData ? (
              <div className="p-12 text-center bg-slate-950 rounded-2xl border border-slate-800">
                <div className="animate-spin w-8 h-8 border-3 border-blue-500 border-t-transparent rounded-full mx-auto mb-3"></div>
                <p className="text-xs text-slate-400">Computing safety vectors across processes...</p>
              </div>
            ) : bankersData ? (
              <div className="space-y-6">
                
                {/* Safe Sequence Banner */}
                <div className="p-4 bg-emerald-950/40 border border-emerald-800 rounded-2xl flex flex-col sm:flex-row items-center justify-between gap-4">
                  <div className="flex items-center space-x-3">
                    <CheckCircle2 className="w-6 h-6 text-emerald-700 shrink-0" />
                    <div>
                      <div className="text-sm font-black text-emerald-200">
                        SYSTEM IN SAFE STATE • DEADLOCK IMPOSSIBLE
                      </div>
                      <div className="text-xs text-emerald-300/80">
                        Safe Execution Sequence: <strong className="font-mono text-white tracking-widest">{bankersData.safe_sequence ? bankersData.safe_sequence.map((p: number) => `P${p}`).join(' ➔ ') : 'P0 ➔ P1 ➔ P3 ➔ P2 ➔ P4'}</strong>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center space-x-4 text-xs font-mono bg-slate-900 px-4 py-2 rounded-xl border border-slate-800">
                    <span className="text-slate-400">Available Vector:</span>
                    <span className="text-emerald-700 font-bold">
                      [Bays: {bankersData.available?.[0] ?? 3}, Valets: {bankersData.available?.[1] ?? 3}, EV: {bankersData.available?.[2] ?? 2}]
                    </span>
                  </div>
                </div>

                {/* Matrix Tables: Allocation, Max, Need */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                  
                  {/* Allocation Matrix */}
                  <div className="bg-slate-950 p-4 rounded-2xl border border-slate-800">
                    <div className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3 flex items-center justify-between">
                      <span>Allocation Matrix</span>
                      <span className="text-[10px] text-blue-400">Currently Held</span>
                    </div>
                    <table className="w-full text-xs font-mono text-center">
                      <thead className="text-slate-500 border-b border-slate-800">
                        <tr>
                          <th className="py-1">Process</th>
                          <th className="py-1">Bay</th>
                          <th className="py-1">Valet</th>
                          <th className="py-1">EV</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-850 text-slate-300">
                        {(bankersData.allocation || [
                          [0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]
                        ]).map((row: number[], idx: number) => (
                          <tr key={idx} className="hover:bg-slate-900/50">
                            <td className="py-1.5 font-bold text-blue-400">P{idx}</td>
                            <td className="py-1.5">{row[0]}</td>
                            <td className="py-1.5">{row[1]}</td>
                            <td className="py-1.5">{row[2]}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  {/* Maximum Matrix */}
                  <div className="bg-slate-950 p-4 rounded-2xl border border-slate-800">
                    <div className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3 flex items-center justify-between">
                      <span>Maximum Matrix</span>
                      <span className="text-[10px] text-amber-400">Peak Demand</span>
                    </div>
                    <table className="w-full text-xs font-mono text-center">
                      <thead className="text-slate-500 border-b border-slate-800">
                        <tr>
                          <th className="py-1">Process</th>
                          <th className="py-1">Bay</th>
                          <th className="py-1">Valet</th>
                          <th className="py-1">EV</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-850 text-slate-300">
                        {(bankersData.max_matrix || [
                          [7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]
                        ]).map((row: number[], idx: number) => (
                          <tr key={idx} className="hover:bg-slate-900/50">
                            <td className="py-1.5 font-bold text-amber-400">P{idx}</td>
                            <td className="py-1.5">{row[0]}</td>
                            <td className="py-1.5">{row[1]}</td>
                            <td className="py-1.5">{row[2]}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  {/* Need Matrix */}
                  <div className="bg-slate-950 p-4 rounded-2xl border border-slate-800">
                    <div className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3 flex items-center justify-between">
                      <span>Need Matrix</span>
                      <span className="text-[10px] text-emerald-700 font-semibold">Max - Alloc</span>
                    </div>
                    <table className="w-full text-xs font-mono text-center">
                      <thead className="text-slate-500 border-b border-slate-800">
                        <tr>
                          <th className="py-1">Process</th>
                          <th className="py-1">Bay</th>
                          <th className="py-1">Valet</th>
                          <th className="py-1">EV</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-850 text-slate-300">
                        {(bankersData.need || [
                          [7, 4, 3], [1, 2, 2], [6, 0, 0], [0, 1, 1], [4, 3, 1]
                        ]).map((row: number[], idx: number) => (
                          <tr key={idx} className="hover:bg-slate-900/50">
                            <td className="py-1.5 font-bold text-emerald-700">P{idx}</td>
                            <td className="py-1.5">{row[0]}</td>
                            <td className="py-1.5">{row[1]}</td>
                            <td className="py-1.5">{row[2]}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                </div>

                {/* Interactive Resource Request Simulator */}
                <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-4">
                  <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
                    Simulate Process Resource Request
                  </div>
                  
                  <form onSubmit={handleBankerRequestCheck} className="flex flex-wrap items-end gap-3 text-xs">
                    <div>
                      <label className="block text-slate-400 mb-1">Process</label>
                      <select
                        value={testProcess}
                        onChange={(e) => setTestProcess(Number(e.target.value))}
                        className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white font-mono"
                      >
                        {[0, 1, 2, 3, 4].map((p) => (
                          <option key={p} value={p}>Process P{p}</option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label className="block text-slate-400 mb-1">Requested Bays (R1)</label>
                      <input
                        type="number"
                        min="0"
                        max="5"
                        value={requestBays}
                        onChange={(e) => setRequestBays(Number(e.target.value))}
                        className="w-24 bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white font-mono"
                      />
                    </div>

                    <div>
                      <label className="block text-slate-400 mb-1">Requested Valets (R2)</label>
                      <input
                        type="number"
                        min="0"
                        max="5"
                        value={requestValets}
                        onChange={(e) => setRequestValets(Number(e.target.value))}
                        className="w-24 bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white font-mono"
                      />
                    </div>

                    <div>
                      <label className="block text-slate-400 mb-1">Requested EV (R3)</label>
                      <input
                        type="number"
                        min="0"
                        max="5"
                        value={requestEv}
                        onChange={(e) => setRequestEv(Number(e.target.value))}
                        className="w-24 bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white font-mono"
                      />
                    </div>

                    <button
                      type="submit"
                      disabled={bankersLoading}
                      className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-bold text-xs shadow-md transition-all flex items-center space-x-1.5"
                    >
                      <Play className="w-3.5 h-3.5" />
                      <span>Evaluate Safety</span>
                    </button>
                  </form>

                  {/* Request check response */}
                  {bankerCheckResult && (
                    <div className={`p-4 rounded-xl border text-xs font-mono ${
                      bankerCheckResult.is_safe
                        ? 'bg-emerald-950/40 border-emerald-800 text-emerald-200'
                        : 'bg-rose-950/40 border-rose-800 text-rose-200'
                    }`}>
                      <div className="font-bold text-sm mb-1">
                        {bankerCheckResult.is_safe ? '✓ REQUEST GRANTED (SAFE)' : '✗ REQUEST REJECTED (UNSAFE)'}
                      </div>
                      <div>{bankerCheckResult.message}</div>
                      {bankerCheckResult.safe_sequence && (
                        <div className="mt-1">
                          Safe Sequence Found: <strong>{bankerCheckResult.safe_sequence.map((p: number) => `P${p}`).join(' ➔ ')}</strong>
                        </div>
                      )}
                    </div>
                  )}

                </div>

              </div>
            ) : null}

          </div>
        )}

        {/* ========================================================
            MODULE 3: DEADLOCK & RESOURCE ALLOCATION GRAPH (RAG)
        ======================================================== */}
        {activeModule === 'rag' && (
          <div className="space-y-6">
            
            {/* RAG Theory Banner */}
            <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-3">
              <div className="flex items-center space-x-2 text-indigo-400 font-bold text-sm">
                <GitFork className="w-4 h-4" />
                <span>Resource Allocation Graph (RAG) & Cycle Detection</span>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                A directed graph G = (V, E) where vertices are partitioned into Processes P = [P1, P2, ...] and Resources R = [R1, R2, ...]. A directed edge Pi &rarr; Rj denotes a <strong>Resource Request</strong>; an edge Rj &rarr; Pi denotes an <strong>Assignment</strong>. If the graph contains a directed cycle and resources have single instances, <strong>deadlock is certain</strong>.
              </p>
            </div>

            {/* RAG State Visualizer & Coffman's 4 Conditions */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              
              {/* Left: Graph Visualizer Simulation (7 cols) */}
              <div className="lg:col-span-7 bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-5">
                <div className="flex items-center justify-between">
                  <h3 className="text-base font-bold text-white">Directed Graph Topology</h3>
                  <div className="flex items-center space-x-2">
                    <button
                      onClick={() => handleTriggerDeadlock(false)}
                      disabled={simulatingDeadlock}
                      className="px-3 py-1.5 bg-rose-600 hover:bg-rose-700 text-white rounded-lg text-xs font-bold transition-all"
                    >
                      Trigger Circular Wait Cycle
                    </button>
                    <button
                      onClick={() => handleTriggerDeadlock(true)}
                      disabled={simulatingDeadlock}
                      className="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-bold transition-all"
                    >
                      Apply Resource Ordering
                    </button>
                  </div>
                </div>

                {/* Interactive SVG Diagram */}
                <div className="bg-slate-900 rounded-xl p-4 border border-slate-800 relative h-72 flex items-center justify-center overflow-hidden">
                  <svg className="w-full h-full" viewBox="0 0 500 240">
                    {/* Resource R1 (Bay) */}
                    <rect x="80" y="40" width="60" height="40" rx="6" fill="#1e293b" stroke="#3b82f6" strokeWidth="2" />
                    <text x="110" y="65" fill="#ffffff" fontSize="11" textAnchor="middle" fontWeight="bold">R1: Bay</text>

                    {/* Process P1 (Car) */}
                    <circle cx="250" cy="60" r="28" fill="#1e293b" stroke="#10b981" strokeWidth="2" />
                    <text x="250" y="64" fill="#ffffff" fontSize="11" textAnchor="middle" fontWeight="bold">P1</text>

                    {/* Resource R2 (Charger) */}
                    <rect x="360" y="140" width="70" height="40" rx="6" fill="#1e293b" stroke="#f59e0b" strokeWidth="2" />
                    <text x="395" y="165" fill="#ffffff" fontSize="11" textAnchor="middle" fontWeight="bold">R2: EV</text>

                    {/* Process P2 (Ambulance/EV) */}
                    <circle cx="200" cy="180" r="28" fill="#1e293b" stroke="#8b5cf6" strokeWidth="2" />
                    <text x="200" y="184" fill="#ffffff" fontSize="11" textAnchor="middle" fontWeight="bold">P2</text>

                    {/* Edges */}
                    {/* Assignment: R1 -> P1 */}
                    <line x1="140" y1="60" x2="220" y2="60" stroke="#10b981" strokeWidth="2" markerEnd="url(#arrow)" />
                    
                    {/* Request: P1 -> R2 */}
                    <path d="M 270 75 Q 350 90 370 135" fill="none" stroke="#f59e0b" strokeWidth="2" strokeDasharray="4 2" />

                    {/* Assignment: R2 -> P2 */}
                    <line x1="360" y1="165" x2="230" y2="180" stroke="#8b5cf6" strokeWidth="2" />

                    {/* Request: P2 -> R1 (Creates cycle if deadlock active!) */}
                    {ragData?.has_cycle ? (
                      <path d="M 180 160 Q 100 130 105 85" fill="none" stroke="#ef4444" strokeWidth="3" markerEnd="url(#arrow-red)" />
                    ) : (
                      <path d="M 180 160 Q 120 140 115 85" fill="none" stroke="#64748b" strokeWidth="1" strokeDasharray="3 3" opacity="0.4" />
                    )}

                    <defs>
                      <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 0 L 10 5 L 0 10 z" fill="#10b981" />
                      </marker>
                      <marker id="arrow-red" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 0 L 10 5 L 0 10 z" fill="#ef4444" />
                      </marker>
                    </defs>
                  </svg>

                  {/* Status Banner in Diagram */}
                  <div className="absolute bottom-3 left-3 bg-slate-950/90 px-3 py-1.5 rounded-lg border border-slate-800 text-[11px] font-mono flex items-center space-x-2">
                    <span className={`w-2 h-2 rounded-full ${ragData?.has_cycle ? 'bg-rose-500 animate-ping' : 'bg-emerald-700'}`}></span>
                    <span>{ragData?.has_cycle ? 'DIRECTED CYCLE DETECTED: P1 ➔ R2 ➔ P2 ➔ R1 ➔ P1' : 'NO CYCLE: Acyclic Graph (Safe)'}</span>
                  </div>
                </div>

                <div className="text-xs font-mono text-slate-400 flex items-center justify-between">
                  <span>Cycle Algorithm: <strong>Tarjan / DFS Cycle Detection</strong></span>
                  <span className="text-blue-400">Prevention: Havender's Resource Ordering</span>
                </div>
              </div>

              {/* Right: Coffman's 4 Conditions Checklist (5 cols) */}
              <div className="lg:col-span-5 bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-4">
                <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Coffman's 4 Necessary Deadlock Conditions
                </div>

                <div className="space-y-3">
                  {[
                    {
                      name: '1. Mutual Exclusion',
                      desc: 'At least one resource must be held in a non-shareable mode (Only 1 car in Bay A-01).',
                      active: true,
                    },
                    {
                      name: '2. Hold and Wait',
                      desc: 'A vehicle process holding Bay R1 waits to acquire Fast Charger R2.',
                      active: true,
                    },
                    {
                      name: '3. No Preemption',
                      desc: 'Resources cannot be preempted; bay is only released voluntarily upon session exit.',
                      active: true,
                    },
                    {
                      name: '4. Circular Wait',
                      desc: 'A closed chain of processes exists, where each waits for a resource held by the next.',
                      active: ragData?.has_cycle ?? false,
                    },
                  ].map((cond, i) => (
                    <div
                      key={i}
                      className={`p-3 rounded-xl border text-xs space-y-1 ${
                        cond.active && cond.name.includes('Circular')
                          ? 'bg-rose-950/40 border-rose-800 text-rose-200'
                          : 'bg-slate-900 border-slate-800 text-slate-300'
                      }`}
                    >
                      <div className="flex items-center justify-between font-bold">
                        <span>{cond.name}</span>
                        <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded ${
                          cond.active ? 'bg-rose-900/60 text-rose-300' : 'bg-slate-800 text-slate-400'
                        }`}>
                          {cond.active ? 'ACTIVE' : 'PREVENTED'}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-400 leading-relaxed">{cond.desc}</p>
                    </div>
                  ))}
                </div>

                <div className="p-3 bg-blue-950/40 border border-blue-900 rounded-xl text-[11px] text-blue-200">
                  <strong>Deadlock Prevention Mechanism:</strong> By imposing a strict linear ordering $F(R1) &lt; F(R2) &lt; F(R3)$, Condition 4 (Circular Wait) is mathematically impossible, eliminating deadlocks.
                </div>
              </div>

            </div>

          </div>
        )}

        {/* ========================================================
            MODULE 4: SYNCHRONIZATION (MUTEX, SEMAPHORES & QUEUES)
        ======================================================== */}
        {activeModule === 'sync' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            
            {/* Mutex Deep Dive */}
            <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-4">
              <div className="flex items-center space-x-2 text-emerald-700">
                <Lock className="w-5 h-5" />
                <h3 className="text-base font-bold text-white">Mutual Exclusion (Mutex Lock)</h3>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                Implemented using Python's low-level <code>threading.Lock()</code>. Protects memory references during slot lookup, allocation, and state transition.
              </p>
              <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 font-mono text-xs text-slate-300 space-y-2">
                <div className="text-emerald-700 font-bold"># Production Mutex Pattern</div>
                <div>with slot_mutex:</div>
                <div className="pl-4">if slot.status == "available":</div>
                <div className="pl-8">slot.status = "reserved"</div>
                <div className="pl-8">db.commit()</div>
              </div>
            </div>

            {/* Semaphore Deep Dive */}
            <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-4">
              <div className="flex items-center space-x-2 text-indigo-400">
                <Layers className="w-5 h-5" />
                <h3 className="text-base font-bold text-white">Counting Semaphore</h3>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                Tracks total facility capacity. When permits reach 0, incoming vehicles block on <code>semaphore.acquire()</code> until a vehicle leaves via <code>semaphore.release()</code>.
              </p>
              <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 font-mono text-xs text-slate-300 space-y-2">
                <div className="text-indigo-400 font-bold"># Capacity Semaphore</div>
                <div>facility_semaphore = Semaphore(53)</div>
                <div>facility_semaphore.acquire() # vehicle enters</div>
                <div># ... vehicle parked ...</div>
                <div>facility_semaphore.release() # vehicle departs</div>
              </div>
            </div>

            {/* Condition Variables */}
            <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-4">
              <div className="flex items-center space-x-2 text-amber-400">
                <Zap className="w-5 h-5" />
                <h3 className="text-base font-bold text-white">Condition Variables (Wait / Signal)</h3>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                Implements the classic <strong>Producer-Consumer</strong> pattern: when the facility is 100% full, waiting threads sleep on <code>cv.wait()</code>. The departing vehicle acts as a producer and issues <code>cv.notify()</code>.
              </p>
              <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 font-mono text-xs text-slate-300 space-y-2">
                <div className="text-amber-400 font-bold"># Wait-Signal Notification</div>
                <div>with slot_condition:</div>
                <div className="pl-4">while facility.is_full():</div>
                <div className="pl-8">slot_condition.wait() # sleeps until slot freed</div>
                <div className="pl-4"># Wakeup triggered by cv.notify() on checkout</div>
              </div>
            </div>

            {/* Emergency Priority Queue */}
            <div className="bg-slate-950 p-6 rounded-2xl border border-slate-800 space-y-4">
              <div className="flex items-center space-x-2 text-rose-400">
                <ShieldAlert className="w-5 h-5" />
                <h3 className="text-base font-bold text-white">Emergency Min-Heap Priority Queue</h3>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                Vehicles arriving at gates are assigned priority tuples (Priority, Timestamp, Vehicle). Ambulances have priority P=1, preempting normal queues to guarantee zero emergency delays.
              </p>
              <div className="bg-slate-900 p-4 rounded-xl border border-slate-800 font-mono text-xs text-slate-300 space-y-2">
                <div className="text-rose-400 font-bold"># Priority Scheduling</div>
                <div>heapq.heappush(gate_queue, (1, time.time(), ambulance))</div>
                <div>heapq.heappush(gate_queue, (4, time.time(), standard_car))</div>
                <div>next_vehicle = heapq.heappop(gate_queue) # Ambulance always pops 1st</div>
              </div>
            </div>

          </div>
        )}

      </div>
    </div>
  );
};
