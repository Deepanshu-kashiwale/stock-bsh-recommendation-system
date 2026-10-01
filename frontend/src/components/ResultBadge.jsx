export default function ResultBadge({ value }) {
  if (!value) return <span className="badge text-bg-secondary">N/A</span>;

  const cls =
    value === "BUY"
      ? "text-bg-success"
      : value === "SELL"
        ? "text-bg-danger"
        : "text-bg-warning";

  return <span className={`badge ${cls} recommendation-badge`}>{value}</span>;
}