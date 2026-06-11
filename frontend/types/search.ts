export type SearchJobStatus =
  | "queued"
  | "generating_queries"
  | "searching"
  | "enriching"
  | "validating"
  | "deduplicating"
  | "completed"
  | "failed";

export type SearchJob = {
  job_id: string;
  status: SearchJobStatus;
};
