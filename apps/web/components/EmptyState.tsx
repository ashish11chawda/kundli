import Link from "next/link";

export function EmptyState({ message }: { message: string }) {
  return (
    <div className="panel p-8 text-center">
      <p className="mb-4 text-sm" style={{ color: "var(--muted)" }}>
        {message}
      </p>
      <Link href="/" className="btn inline-block no-underline">
        Enter birth details
      </Link>
    </div>
  );
}

export function Loading({ what = "your chart" }: { what?: string }) {
  return (
    <div className="panel p-8 text-sm" style={{ color: "var(--muted)" }}>
      Working out where the planets were — computing {what}…
    </div>
  );
}

export function ErrorPanel({ message }: { message: string }) {
  return (
    <div
      className="panel p-5 text-sm"
      style={{ borderLeft: "3px solid #dc2626" }}
    >
      <strong className="block pb-1">Could not compute the chart</strong>
      <span style={{ color: "var(--muted)" }}>{message}</span>
    </div>
  );
}
