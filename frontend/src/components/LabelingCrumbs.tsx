import { Link } from "react-router-dom";

type Crumb = { to?: string; label: string };

type Props = {
  crumbs: Crumb[];
  backTo: string;
  backLabel: string;
};

/** Breadcrumb trail + explicit back to the previous labeling stage. */
export default function LabelingCrumbs({ crumbs, backTo, backLabel }: Props) {
  return (
    <nav className="labeling-crumbs" aria-label="Breadcrumb">
      <Link to={backTo} className="labeling-crumbs__back" data-testid="labeling-back">
        ← {backLabel}
      </Link>
      <ol className="labeling-crumbs__list">
        {crumbs.map((c, i) => (
          <li key={`${c.label}-${i}`}>
            {i > 0 ? <span className="labeling-crumbs__sep" aria-hidden="true">›</span> : null}
            {c.to && i < crumbs.length - 1 ? (
              <Link to={c.to}>{c.label}</Link>
            ) : (
              <span aria-current={i === crumbs.length - 1 ? "page" : undefined}>{c.label}</span>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
}
