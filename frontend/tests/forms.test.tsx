import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import userEvent from "@testing-library/user-event";
import { expect, it, vi } from "vitest";
import { Login } from "../src/pages/account";
vi.mock("../src/hooks/auth", () => ({
  useAuth: () => ({ user: null, ready: true, accept: vi.fn() }),
}));
it("registration exposes accessible fields and native validation", async () => {
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <Login register />
      </MemoryRouter>
    </QueryClientProvider>,
  );
  const email = screen.getByLabelText("Email");
  await userEvent.type(email, "not-an-email");
  expect(email).toBeInvalid();
  expect(screen.getByLabelText("Password")).toHaveAttribute("minlength", "10");
  expect(screen.getByRole("button", { name: "Create account" })).toBeEnabled();
});
