import { useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { send, post } from "../api/client";
import { Loading, ErrorBox, Pager, Dialog, money } from "../components/ui";
import type { Page, Product, Order, Analytics, Category } from "../types";
export default function Admin() {
  const cache = useQueryClient();
  const [page, setPage] = useState(1);
  const [orderPage, setOrderPage] = useState(1);
  const [edit, setEdit] = useState<Product | "new" | null>(null);
  const products = useQuery({
    queryKey: ["admin-products", page],
    queryFn: () => send<Page<Product>>(`/admin/products?page=${page}`),
  });
  const orders = useQuery({
    queryKey: ["admin-orders", orderPage],
    queryFn: () => send<Page<Order>>(`/admin/orders?page=${orderPage}`),
  });
  const stats = useQuery({
    queryKey: ["analytics"],
    queryFn: () => send<Analytics>("/admin/analytics"),
  });
  const change = useMutation({
    mutationFn: ({ id, status }: { id: number; status: string }) =>
      send(`/admin/orders/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      }),
    onSuccess: () => {
      void cache.invalidateQueries();
    },
  });
  const next: Record<string, string[]> = {
    pending: ["confirmed", "cancelled"],
    confirmed: ["shipped", "cancelled"],
    paid: ["shipped"],
    shipped: ["delivered"],
  };
  return (
    <section className="section">
      <span className="eyebrow">BEHIND THE COLLECTION</span>
      <h1 className="page-title">Admin workspace</h1>
      <div className="panel">
        <h2>Recommendation performance</h2>
        {stats.isPending ? (
          <Loading />
        ) : stats.error ? (
          <ErrorBox error={stats.error} />
        ) : (
          <>
            <p className="price">
              {(stats.data.ctr * 100).toFixed(1)}% click-through rate
            </p>
            <div className="stats">
              {Object.entries(stats.data.events).map(([key, count]) => (
                <span key={key}>
                  {key.replaceAll("_", " ")}: <strong>{count}</strong>
                </span>
              ))}
            </div>
            <p>{stats.data.note}</p>
          </>
        )}
      </div>
      <div className="section-head">
        <h2>Products</h2>
        <button onClick={() => setEdit("new")}>Add product</button>
      </div>
      {products.isPending ? (
        <Loading />
      ) : products.error ? (
        <ErrorBox error={products.error} />
      ) : (
        <>
          {products.data.items.map((p) => (
            <div className="order-row" key={p.product_id}>
              <span>
                {p.product_name} · {p.stock_quantity} in stock ·{" "}
                {p.is_active ? "Active" : "Hidden"}
              </span>
              <strong>{money(p.unit_price)}</strong>
              <button onClick={() => setEdit(p)}>Edit {p.product_name}</button>
            </div>
          ))}
          <Pager {...products.data} set={setPage} />
        </>
      )}
      <h2>Orders</h2>
      {change.error && <ErrorBox error={change.error} />}{" "}
      {orders.isPending ? (
        <Loading />
      ) : orders.error ? (
        <ErrorBox error={orders.error} />
      ) : (
        <>
          {orders.data.items.map((o) => (
            <div className="order-row" key={o.order_id}>
              <span>{o.order_number}</span>
              <span className="badge">{o.status}</span>
              <div>
                {(next[o.status] || []).map((status) => (
                  <button
                    key={status}
                    disabled={change.isPending}
                    onClick={() => change.mutate({ id: o.order_id, status })}
                  >
                    {status}
                  </button>
                ))}
              </div>
            </div>
          ))}
          <Pager {...orders.data} set={setOrderPage} />
        </>
      )}
      {edit && <Editor product={edit} close={() => setEdit(null)} />}
    </section>
  );
}
function Editor({
  product,
  close,
}: {
  product: Product | "new";
  close: () => void;
}) {
  const cache = useQueryClient();
  const cats = useQuery({
    queryKey: ["categories"],
    queryFn: () => send<Category[]>("/categories"),
  });
  const save = useMutation({
    mutationFn: (data: object) =>
      product === "new"
        ? post("/admin/products", data)
        : send(`/admin/products/${product.product_id}`, {
            method: "PUT",
            body: JSON.stringify(data),
          }),
    onSuccess: () => {
      void cache.invalidateQueries();
      close();
    },
  });
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    save.mutate({
      product_code: data.get("code"),
      product_name: data.get("name"),
      description: data.get("description"),
      category_id: Number(data.get("category")),
      unit_price: data.get("price"),
      unit_cost: data.get("cost"),
      stock_quantity: Number(data.get("stock")),
      is_active: data.get("active") === "on",
    });
  }
  const p = product === "new" ? null : product;
  return (
    <Dialog title={p ? "Edit product" : "Add product"} close={close}>
      <form onSubmit={submit}>
        {cats.error && <ErrorBox error={cats.error} />}
        <label>
          Product code
          <input
            name="code"
            required
            maxLength={20}
            defaultValue={p?.product_code}
          />
        </label>
        <label>
          Name
          <input
            name="name"
            required
            maxLength={150}
            defaultValue={p?.product_name}
          />
        </label>
        <label>
          Description
          <textarea
            name="description"
            required
            maxLength={500}
            defaultValue={p?.description || ""}
          />
        </label>
        <label>
          Category
          <select name="category" required defaultValue={p?.category_id}>
            {cats.data?.map((c) => (
              <option key={c.category_id} value={c.category_id}>
                {c.category_name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Price
          <input
            name="price"
            type="number"
            min="0"
            step="0.01"
            required
            defaultValue={p?.unit_price}
          />
        </label>
        <label>
          Cost (enter current cost)
          <input name="cost" type="number" min="0" step="0.01" required />
        </label>
        <label>
          Stock
          <input
            name="stock"
            type="number"
            min="0"
            max="1000000"
            required
            defaultValue={p?.stock_quantity || 0}
          />
        </label>
        <label className="check">
          <input
            name="active"
            type="checkbox"
            defaultChecked={p?.is_active ?? true}
          />{" "}
          Active
        </label>
        {save.error && <ErrorBox error={save.error} />}
        <button className="button" disabled={save.isPending}>
          Save product
        </button>
      </form>
    </Dialog>
  );
}
