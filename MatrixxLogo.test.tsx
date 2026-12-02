import { render, screen } from "@testing-library/react";
import { MatrixxLogo } from "../components/MatrixxLogo";

describe("MatrixxLogo", () => {
  it("renders wordmark and geometric SVG", () => {
    render(<MatrixxLogo />);
    expect(screen.getByTestId("matrixx-logo")).toBeInTheDocument();
    expect(screen.getByText("MATRIXX")).toBeInTheDocument();
  });
});
