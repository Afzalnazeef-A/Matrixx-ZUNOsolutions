import { render, screen } from "@testing-library/react";
import { SeverityBadge } from "../components/SeverityBadge";

describe("SeverityBadge", () => {
  it("renders CRITICAL severity label", () => {
    render(<SeverityBadge severity="CRITICAL" />);
    expect(screen.getByText("CRITICAL")).toBeInTheDocument();
  });
});
