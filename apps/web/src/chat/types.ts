export type Product = {
  image_url: string;
  price: number | null;
  description: string;
  id?: string;
  rating?: number;
  rating_count?: number;
};

export type Turn = {
  id: string;
  question: string;
  steps: string[];
  status: "running" | "done" | "error" | "stopped";
  answer: string;
  products: Product[];
  traceId: string;
  error?: string;
  /** Loaded from an earlier visit, so its answer isn't animated again. */
  restored?: boolean;
};

export type FinalAnswer = {
  answer: string;
  used_context: Product[];
  trace_id: string;
};
