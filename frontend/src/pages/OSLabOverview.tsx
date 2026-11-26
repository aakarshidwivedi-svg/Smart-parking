import React from 'react';
import { AlertTriangle, GitFork, Layers, LockKeyhole, ShieldCheck } from 'lucide-react';

const concepts = [
  {
    icon: AlertTriangle,
    title: 'Race conditions',
    description: 'Concurrent operations on shared state can overwrite one another and produce inconsistent results.',
    accent: 'bg-rose-50 text-rose-700',
  },
  {
    icon: LockKeyhole,
    title: 'Mutex locks',
    description: 'A mutual-exclusion lock protects a critical section so only one thread updates shared parking data at a time.',
    accent: 'bg-amber-50 text-amber-700',
  },
  {
    icon: Layers,
    title: 'Semaphores',
    description: 'A counting semaphore models limited capacity and blocks additional work while all permits are in use.',
    accent: 'bg-emerald-50 text-emerald-700',
  },
  {
    icon: GitFork,
    title: 'Deadlocks',
    description: 'Circular resource dependencies can leave processes waiting indefinitely; consistent lock ordering helps prevent them.',
    accent: 'bg-purple-50 text-purple-700',
  },
  {
    icon: ShieldCheck,
    title: "Banker's algorithm",
    description: 'A safe-state check evaluates whether a resource request can be granted without risking deadlock.',
    accent: 'bg-blue-50 text-blue-700',
  },
];

export const OSLabOverview: React.FC = () => (
  <div className="min-h-screen bg-slate-50 py-12">
    <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
      <header className="mx-auto mb-10 max-w-3xl text-center">
        <p className="text-xs font-bold uppercase tracking-widest text-brand-600">Operating Systems Concepts</p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-navy-900 sm:text-4xl">Concurrency in a parking system</h1>
        <p className="mt-4 text-sm leading-relaxed text-slate-600">
          This static overview explains how operating-system synchronization ideas apply to shared parking capacity.
          Interactive simulations and live API actions are not enabled in this informational edition.
        </p>
      </header>

      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {concepts.map(({ icon: Icon, title, description, accent }) => (
          <article key={title} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className={`mb-4 flex h-11 w-11 items-center justify-center rounded-xl ${accent}`}>
              <Icon className="h-5 w-5" />
            </div>
            <h2 className="text-base font-bold text-navy-900">{title}</h2>
            <p className="mt-2 text-sm leading-relaxed text-slate-600">{description}</p>
          </article>
        ))}
      </div>

      <div className="mt-8 rounded-2xl border border-blue-100 bg-blue-50 p-5 text-sm leading-relaxed text-blue-900">
        Example: the lot capacity acts like a finite resource. A semaphore can limit occupancy, while a mutex protects
        updates to each bay and its availability count.
      </div>
    </div>
  </div>
);
