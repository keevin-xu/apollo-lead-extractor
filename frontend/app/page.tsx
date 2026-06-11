import { SearchForm } from "@/components/SearchForm";

export default function HomePage() {
  return (
    <main className="min-h-screen bg-slate-50">
      <div className="mx-auto flex max-w-7xl flex-col gap-6 px-5 py-8 sm:px-6 lg:px-8">
        <header className="flex flex-col gap-4 border-b border-slate-200 pb-6 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-sm font-medium text-slate-500">Lead search</p>
            <h1 className="mt-2 text-3xl font-semibold tracking-normal text-slate-950">
              Apollo Searcher
            </h1>
            <p className="mt-3 max-w-3xl text-sm leading-6 text-slate-600">
              Build a structured Apollo search job from role, location, company,
              keyword, and email constraints.
            </p>
          </div>
          <div className="grid grid-cols-3 gap-3 rounded-lg border border-slate-200 bg-white p-3 text-center shadow-sm">
            <Metric label="Stage" value="Form" />
            <Metric label="Verifier" value="Skipped" />
            <Metric label="Export" value="CSV" />
          </div>
        </header>

        <SearchForm />
      </div>
    </main>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="min-w-20 px-2">
      <div className="text-xs font-medium uppercase text-slate-500">{label}</div>
      <div className="mt-1 text-sm font-semibold text-slate-950">{value}</div>
    </div>
  );
}
