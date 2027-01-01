"use client";

import { useEffect, useRef } from "react";
import { Mascot } from "./Mascot";

/** Hops in, wiggles its ears and blinks, then watches the pointer. */
export function HomeMascot() {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    function look(event: PointerEvent) {
      const el = ref.current;
      if (!el) return;
      const box = el.getBoundingClientRect();
      const x = event.clientX - (box.left + box.width / 2);
      const y = event.clientY - (box.top + box.height / 2);
      const far = Math.max(Math.hypot(x, y), 120);
      el.style.setProperty("--look-x", `${((x / far) * 2).toFixed(2)}px`);
      el.style.setProperty("--look-y", `${((y / far) * 1.6).toFixed(2)}px`);
    }
    addEventListener("pointermove", look, { passive: true });
    return () => removeEventListener("pointermove", look);
  }, []);

  return (
    <div ref={ref} className="home-mascot mb-5 flex justify-center">
      <Mascot size={96} />
    </div>
  );
}
