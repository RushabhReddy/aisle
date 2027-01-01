// A retriever whose head is a shopping bag: it fetches what you ask for.
// Same artwork as public/logo.svg (full) and src/app/icon.svg (simplified).
const ear = "M20.5 16C10 13.5 3 22 3 33.5 3 41 5.8 46 10.3 46c5.7 0 6.9-6.5 7.7-13.5.7-6.5 4.5-10 2.5-16.5z";

// Below about 40px the mouth and eye glints blur, so the face is simplified.
export function Mascot({ size, searching = false }: { size: number; searching?: boolean }) {
  const simple = size < 40;
  return (
    <svg aria-hidden width={size} height={size} viewBox="0 0 64 64" className="shrink-0">
      <path d="M23 20v-4a9 9 0 0 1 18 0v4" fill="none" stroke="var(--mascot-deep)" strokeWidth={5} strokeLinecap="round" />
      <path d="M19 16h26a5 5 0 0 1 5 4.6l2.5 32A6 6 0 0 1 46.5 59h-29a6 6 0 0 1-6-6.4l2.5-32A5 5 0 0 1 19 16z" fill="var(--mascot)" />
      <g fill="var(--mascot-deep)">
        <path d={ear} className={searching ? "ear ear-wiggle" : "ear"} />
        <g transform="matrix(-1 0 0 1 64 0)">
          <path d={ear} className={searching ? "ear ear-wiggle" : "ear"} />
        </g>
      </g>
      {simple ? (
        <>
          <ellipse cx="32" cy="45.5" rx="12" ry="9.5" fill="#fff" />
          <g fill="var(--mascot-ink)">
            <circle cx="25" cy="29.5" r="4.2" />
            <circle cx="39" cy="29.5" r="4.2" />
            <ellipse cx="32" cy="43.5" rx="6" ry="4.5" />
          </g>
        </>
      ) : (
        <>
          <ellipse cx="32" cy="45.5" rx="11" ry="9" fill="#fff" />
          <path d="M28 39.5h8c1.6 0 2.3 1.7 1.3 2.9l-3.6 3.7a2.4 2.4 0 0 1-3.4 0l-3.6-3.7c-1-1.2-.3-2.9 1.3-2.9z" fill="var(--mascot-ink)" />
          <path d="M32 46v2.5M27 48.5c1.2 2.6 4.2 2.6 5 0 .8 2.6 3.8 2.6 5 0" fill="none" stroke="var(--mascot-ink)" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
          <g className="mascot-eyes">
            <g fill="var(--mascot-ink)">
              <circle cx="25" cy="30.5" r="3.4" />
              <circle cx="39" cy="30.5" r="3.4" />
            </g>
            <g fill="#fff">
              <circle cx="26.2" cy="29.3" r="1.1" />
              <circle cx="40.2" cy="29.3" r="1.1" />
            </g>
          </g>
        </>
      )}
    </svg>
  );
}
