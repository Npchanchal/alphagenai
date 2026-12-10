import { Outlet } from "react-router-dom";
import FinOpsNav from "../../components/FinOpsNav";

/** Apex citealpha.com/finops/* — keep GCI chrome; add FinOps section nav. */
export default function FinOpsApexLayout() {
  return (
    <div className="finops-apex" data-testid="finops-apex">
      <div className="finops-apex-nav panel">
        <FinOpsNav />
      </div>
      <Outlet />
    </div>
  );
}
