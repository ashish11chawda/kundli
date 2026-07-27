"use client";

import { useGlossary } from "@/lib/useGlossary";

/** A technical term with its plain-English meaning one hover away.
 *
 * The Sanskrit stays on screen -- the goal is that someone reads their chart and
 * also learns the vocabulary, rather than having it hidden from them.
 */
export function Term({
  children,
  k,
}: {
  children: React.ReactNode;
  /** Key into the glossary's `terms` map. */
  k: string;
}) {
  const glossary = useGlossary();
  const tip = glossary?.terms[k];

  if (!tip) return <>{children}</>;

  return (
    <span className="term" tabIndex={0} data-tip={tip}>
      {children}
    </span>
  );
}
