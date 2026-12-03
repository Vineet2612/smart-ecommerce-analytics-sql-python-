import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { Loading, ErrorBox, Empty, Pager, Card } from "../src/components/ui";
import type { Product } from "../src/types";
describe("Shared UI", () => {
  it("announces loading and readable errors", () => {
    render(
      <>
        <Loading />
        <ErrorBox error={new Error("Stock changed")} />
      </>,
    );
    expect(screen.getByRole("status")).toHaveTextContent("Loading");
    expect(screen.getByRole("alert")).toHaveTextContent("Stock changed");
  });
  it("offers a way out of an empty state", () => {
    render(
      <MemoryRouter>
        <Empty title="Nothing here" text="Try another filter" />
      </MemoryRouter>,
    );
    expect(screen.getByRole("link")).toHaveAttribute("href", "/products");
  });
  it("supports keyboard pagination and page boundaries", async () => {
    const set = vi.fn();
    render(<Pager page={1} total={20} size={12} set={set} />);
    expect(screen.getByRole("button", { name: "Previous" })).toBeDisabled();
    await userEvent.tab();
    await userEvent.keyboard("{Enter}");
    expect(set).toHaveBeenCalledWith(2);
  });
  it("shows recommendation reasons beside a product", () => {
    const product: Product = {
      product_id: 1,
      product_code: "P1",
      product_name: "Mouse",
      category_id: 1,
      description: "A useful mouse",
      unit_price: "100.00",
      stock_quantity: 2,
      is_active: true,
      created_at: "2026-01-01",
    };
    render(
      <MemoryRouter>
        <Card product={product} reason="Popular with customers" />
      </MemoryRouter>,
    );
    expect(screen.getByText("Popular with customers")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "View Mouse" })).toHaveAttribute(
      "href",
      "/products/1",
    );
  });
});
