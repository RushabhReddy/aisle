export type Product = {
  image_url: string;
  price: number | null;
  description: string;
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
};

export type FinalAnswer = {
  answer: string;
  used_context: Product[];
  trace_id: string;
};
