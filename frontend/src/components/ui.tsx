import { useEffect, useRef, type ReactNode } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Package,
  ShoppingBag,
  Laptop,
  Headphones,
  Coffee,
  BookOpen,
  Watch,
  Mouse,
  Keyboard,
  Camera,
  Plug,
  Monitor,
  Footprints,
  Armchair,
  Backpack,
} from "lucide-react";
import type { Product } from "../types";
export const money = (value: string | number) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(Number(value));
export function Loading() {
  return (
    <div role="status" className="skeleton">
      Loading your next find…
      <div />
      <div />
      <div />
    </div>
  );
}
export function ErrorBox({ error }: { error: unknown }) {
  return (
    <p role="alert" className="error">
      {error instanceof Error
        ? error.message
        : "Something went wrong. Please try again."}
    </p>
  );
}
export function Empty({ title, text }: { title: string; text: string }) {
  return (
    <div className="empty">
      <ShoppingBag size={36} />
      <h2>{title}</h2>
      <p>{text}</p>
      <Link className="button" to="/products">
        Explore the collection <ArrowRight size={16} />
      </Link>
    </div>
  );
}
export function Art({
  product,
}: {
  product: Pick<Product, "product_name" | "category_id">;
}) {
  const name = product.product_name.toLowerCase();
  const Icon = name.includes("headphone")
    ? Headphones
    : name.includes("mouse")
      ? Mouse
      : name.includes("keyboard")
        ? Keyboard
        : name.includes("webcam")
          ? Camera
          : name.includes("hub") || name.includes("charger")
            ? Plug
            : name.includes("monitor")
              ? Monitor
              : name.includes("coffee")
                ? Coffee
                : name.includes("book") && !name.includes("probook")
                  ? BookOpen
                  : name.includes("watch")
                    ? Watch
                    : name.includes("chair")
                      ? Armchair
                      : name.includes("backpack")
                        ? Backpack
                        : name.includes("shoes")
                          ? Footprints
                          : name.includes("laptop") || name.includes("phone")
                            ? Laptop
                            : Package;
  return (
    <div aria-hidden="true" className={`art tone-${product.category_id % 4}`}>
      <span className="art-circle" />
      <Icon strokeWidth={1.1} />
    </div>
  );
}
export function Card({
  product,
  reason,
  onClick,
}: {
  product: Product;
  reason?: string;
  onClick?: () => void;
}) {
  return (
    <article className="card">
      <Link
        to={`/products/${product.product_id}`}
        onClick={onClick}
        aria-label={`View ${product.product_name}`}
      >
        <Art product={product} />
      </Link>
      <div className="card-info">
        <span className="eyebrow">
          {product.stock_quantity ? "EVERYDAY ESSENTIAL" : "OUT OF STOCK"}
        </span>
        <h3>
          <Link to={`/products/${product.product_id}`} onClick={onClick}>
            {product.product_name}
          </Link>
        </h3>
        <p>{product.description}</p>
        <strong>{money(product.unit_price)}</strong>
        <Link
          className="card-action"
          to={`/products/${product.product_id}`}
          onClick={onClick}
          aria-label={`Shop ${product.product_name}`}
        >
          View details <ArrowRight size={16} />
        </Link>
        {reason && (
          <aside>
            <span>WHY THIS PICK</span>
            <p>{reason}</p>
          </aside>
        )}
      </div>
    </article>
  );
}
export function Grid({ children }: { children: ReactNode }) {
  return <div className="grid">{children}</div>;
}
export function Pager({
  page,
  total,
  size,
  set,
}: {
  page: number;
  total: number;
  size: number;
  set: (page: number) => void;
}) {
  const last = Math.max(1, Math.ceil(total / size));
  return (
    <nav className="pager" aria-label="Pagination">
      <button disabled={page <= 1} onClick={() => set(page - 1)}>
        Previous
      </button>
      <span>
        Page {page} of {last}
      </span>
      <button disabled={page >= last} onClick={() => set(page + 1)}>
        Next
      </button>
    </nav>
  );
}
export function Dialog({
  title,
  children,
  close,
}: {
  title: string;
  children: ReactNode;
  close: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null;
    ref.current?.showModal();
    return () => previous?.focus();
  }, []);
  return (
    <dialog ref={ref} onCancel={close} aria-labelledby="dialog-title">
      <h2 id="dialog-title">{title}</h2>
      {children}
      <button onClick={close}>Close</button>
    </dialog>
  );
}
