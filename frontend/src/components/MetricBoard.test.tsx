import { describe, expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import MetricBoard from "./MetricBoard";

describe("MetricBoard", () => {
  it("renders scored, context, and sector gaps", () => {
    const html = renderToStaticMarkup(
      <MetricBoard
        relevance={{
          sector: "IT Services",
          expected: [{ metric: "rd_spend_pct_of_revenue", display_name: "R&D spend % of revenue" }],
          scored: [
            {
              metric: "revenue_growth_cc_pct",
              display_name: "Revenue growth (constant currency) %",
              gci: 80,
              periods: 5,
              sector_tagged: false,
              role: "composite",
            },
          ],
          context: [
            {
              metric: "operating_margin_pct",
              display_name: "Operating margin %",
              gci: 100,
              periods: 1,
              role: "context",
            },
          ],
          gaps: [
            {
              metric: "rd_spend_pct_of_revenue",
              display_name: "R&D spend % of revenue",
              gap_reason: "unscored_sector_metric",
              role: "gap",
            },
          ],
          metric_gap_count: 1,
        }}
      />,
    );
    expect(html).toContain('data-testid="metric-board-scored"');
    expect(html).toContain("constant currency");
    expect(html).toContain('data-testid="metric-board-context"');
    expect(html).toContain("Operating margin");
    expect(html).toContain('data-testid="metric-board-gaps"');
    expect(html).toContain("Not scored yet");
  });
});
