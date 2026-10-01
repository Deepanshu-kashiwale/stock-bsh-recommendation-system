export default function Navbar({ title }) {
  return (
    <nav className="navbar navbar-expand-lg bg-dark navbar-dark shadow-sm">
      <div className="container-fluid px-4">
        <span className="navbar-brand fw-bold">
          <i className="bi bi-graph-up-arrow me-2"></i>
          {title}
        </span>
      </div>
    </nav>
  );
}