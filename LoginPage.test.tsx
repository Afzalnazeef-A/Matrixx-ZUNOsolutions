import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { AuthProvider } from "../context/AuthContext";
import { LoginPage } from "../pages/LoginPage";

describe("LoginPage", () => {
  it("toggles between login and register tabs and password visibility", () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <LoginPage />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(screen.getByText("Sign In to MATRIXX")).toBeInTheDocument();
    fireEvent.click(screen.getByText("register"));
    expect(screen.getByText("Create Security Account")).toBeInTheDocument();

    const toggleBtn = screen.getByLabelText("Toggle password visibility");
    fireEvent.click(toggleBtn);
    const pwdInput = screen.getByPlaceholderText("••••••••") as HTMLInputElement;
    expect(pwdInput.type).toBe("text");
  });
});
