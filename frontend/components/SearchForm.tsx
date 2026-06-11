"use client";

import { FormEvent, ReactNode, useMemo, useState } from "react";

import { createSearchJob } from "@/lib/api";

type FormState = {
  target_role: string;
  location: string;
  industry: string;
  seniority: string[];
  company_size: string[];
  specialization: string;
  skills_keywords: string;
  exclude_keywords: string;
  target_leads: number;
  email_type: string;
  minimum_email_status: string;
};

const seniorityOptions = [
  "entry",
  "mid-level",
  "senior",
  "staff",
  "manager",
  "director",
  "vp",
  "c_suite"
];

const companySizeOptions = [
  "1-10",
  "11-50",
  "51-200",
  "201-1000",
  "1001-5000",
  "5001-10000",
  "10000+"
];

const initialForm: FormState = {
  target_role: "Infrastructure developer",
  location: "United States",
  industry: "developer tools, cloud, B2B SaaS",
  seniority: ["senior", "staff"],
  company_size: ["51-200", "201-1000"],
  specialization: "platform engineering / cloud infrastructure",
  skills_keywords: "Kubernetes, Terraform, AWS, CI/CD",
  exclude_keywords: "recruiter, sales, student, intern",
  target_leads: 100,
  email_type: "work",
  minimum_email_status: "valid"
};

function splitList(value: string) {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

function toggleValue(values: string[], value: string) {
  return values.includes(value)
    ? values.filter((item) => item !== value)
    : [...values, value];
}

export function SearchForm() {
  const [form, setForm] = useState<FormState>(initialForm);
  const [status, setStatus] = useState<"idle" | "submitting" | "success" | "error">(
    "idle"
  );
  const [message, setMessage] = useState("");

  const payload = useMemo(
    () => ({
      target_role: form.target_role,
      location: form.location,
      industry: splitList(form.industry),
      seniority: form.seniority,
      company_size: form.company_size,
      specialization: form.specialization,
      skills_keywords: splitList(form.skills_keywords),
      exclude_keywords: splitList(form.exclude_keywords),
      target_leads: form.target_leads,
      email_type: form.email_type,
      minimum_email_status: form.minimum_email_status
    }),
    [form]
  );

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStatus("submitting");
    setMessage("");

    try {
      const result = await createSearchJob(payload);
      setStatus("success");
      setMessage(`Created search job ${result.job_id} with status ${result.status}.`);
    } catch {
      setStatus("error");
      setMessage(
        "The form is ready, but the backend API is not reachable yet. You can still use the payload preview for development."
      );
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_360px]">
      <form
        onSubmit={handleSubmit}
        className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm"
      >
        <div className="grid gap-5 md:grid-cols-2">
          <Field label="Target role / profession">
            <input
              value={form.target_role}
              onChange={(event) =>
                setForm({ ...form, target_role: event.target.value })
              }
              className="field-input"
              placeholder="Infrastructure developer"
              required
            />
          </Field>

          <Field label="Location">
            <input
              value={form.location}
              onChange={(event) => setForm({ ...form, location: event.target.value })}
              className="field-input"
              placeholder="United States"
            />
          </Field>

          <Field label="Industry">
            <input
              value={form.industry}
              onChange={(event) => setForm({ ...form, industry: event.target.value })}
              className="field-input"
              placeholder="developer tools, cloud, B2B SaaS"
            />
          </Field>

          <Field label="Specialization / focus area">
            <input
              value={form.specialization}
              onChange={(event) =>
                setForm({ ...form, specialization: event.target.value })
              }
              className="field-input"
              placeholder="platform engineering"
            />
          </Field>

          <Field label="Seniority" wide>
            <div className="option-grid">
              {seniorityOptions.map((option) => (
                <ToggleOption
                  key={option}
                  label={option}
                  active={form.seniority.includes(option)}
                  onClick={() =>
                    setForm({
                      ...form,
                      seniority: toggleValue(form.seniority, option)
                    })
                  }
                />
              ))}
            </div>
          </Field>

          <Field label="Company size" wide>
            <div className="option-grid">
              {companySizeOptions.map((option) => (
                <ToggleOption
                  key={option}
                  label={option}
                  active={form.company_size.includes(option)}
                  onClick={() =>
                    setForm({
                      ...form,
                      company_size: toggleValue(form.company_size, option)
                    })
                  }
                />
              ))}
            </div>
          </Field>

          <Field label="Skills / keywords">
            <textarea
              value={form.skills_keywords}
              onChange={(event) =>
                setForm({ ...form, skills_keywords: event.target.value })
              }
              className="field-textarea"
              placeholder="Kubernetes, Terraform, AWS"
            />
          </Field>

          <Field label="Exclude roles / keywords">
            <textarea
              value={form.exclude_keywords}
              onChange={(event) =>
                setForm({ ...form, exclude_keywords: event.target.value })
              }
              className="field-textarea"
              placeholder="recruiter, sales, intern"
            />
          </Field>

          <Field label="Target number of leads">
            <input
              type="number"
              min={1}
              max={1000}
              value={form.target_leads}
              onChange={(event) =>
                setForm({ ...form, target_leads: Number(event.target.value) })
              }
              className="field-input"
            />
          </Field>

          <Field label="Email type">
            <select
              value={form.email_type}
              onChange={(event) =>
                setForm({ ...form, email_type: event.target.value })
              }
              className="field-input"
            >
              <option value="work">Work emails only</option>
              <option value="any">Any Apollo email</option>
            </select>
          </Field>

          <Field label="Minimum email status">
            <select
              value={form.minimum_email_status}
              onChange={(event) =>
                setForm({ ...form, minimum_email_status: event.target.value })
              }
              className="field-input"
            >
              <option value="valid">Valid</option>
              <option value="verified">Verified</option>
              <option value="likely">Likely</option>
              <option value="any">Any</option>
            </select>
          </Field>
        </div>

        <div className="mt-6 flex flex-col gap-3 border-t border-slate-200 pt-5 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-sm text-slate-600">
            Development caps should be enforced by the backend before Apollo calls.
          </p>
          <button
            type="submit"
            disabled={status === "submitting"}
            className="inline-flex min-h-10 items-center justify-center rounded-md bg-slate-950 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-400"
          >
            {status === "submitting" ? "Creating..." : "Create search job"}
          </button>
        </div>

        {message ? (
          <div
            className={`mt-4 rounded-md border px-4 py-3 text-sm ${
              status === "success"
                ? "border-emerald-200 bg-emerald-50 text-emerald-800"
                : "border-amber-200 bg-amber-50 text-amber-900"
            }`}
          >
            {message}
          </div>
        ) : null}
      </form>

      <aside className="rounded-lg border border-slate-200 bg-slate-950 p-5 text-white shadow-sm">
        <div>
          <h2 className="text-base font-semibold">Request payload</h2>
          <p className="mt-1 text-sm text-slate-300">
            This is the JSON sent to the backend.
          </p>
        </div>
        <pre className="mt-4 max-h-[640px] overflow-auto rounded-md bg-black/40 p-4 text-xs leading-5 text-slate-100">
          {JSON.stringify(payload, null, 2)}
        </pre>
      </aside>
    </div>
  );
}

function Field({
  label,
  children,
  wide = false
}: {
  label: string;
  children: ReactNode;
  wide?: boolean;
}) {
  return (
    <label className={`flex flex-col gap-2 ${wide ? "md:col-span-2" : ""}`}>
      <span className="text-sm font-medium text-slate-800">{label}</span>
      {children}
    </label>
  );
}

function ToggleOption({
  label,
  active,
  onClick
}: {
  label: string;
  active: boolean;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`min-h-9 rounded-md border px-3 py-2 text-left text-sm transition ${
        active
          ? "border-slate-950 bg-slate-950 text-white"
          : "border-slate-200 bg-white text-slate-700 hover:border-slate-400"
      }`}
      aria-pressed={active}
    >
      {label}
    </button>
  );
}
