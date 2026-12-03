import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, ArrowRight, ShoppingBag } from "lucide-react";
import { send, post } from "../api/client";
import {
  Art,
  Card,
  Grid,
  Loading,
  ErrorBox,
  Empty,
  money,
  Pager,
  Dialog,
} from "../components/ui";
import { useAuth } from "../hooks/auth";
import type {
  Product,
  Cart as CartData,
  CartItem,
  Order,
  Page,
  Rec,
} from "../types";
export function Detail() {
  const { id } = useParams();
  const { user } = useAuth();
  const go = useNavigate();
  const cache = useQueryClient();
  const [qty, setQty] = useState(1);
  const product = useQuery({
    queryKey: ["product", id],
    queryFn: () => send<Product>(`/products/${id}`),
  });
  const mutation = useMutation({
    mutationFn: () =>
      post("/cart/items", { product_id: Number(id), quantity: qty }),
    onSuccess: () => {
      void cache.invalidateQueries({ queryKey: ["cart"] });
    },
  });
  useEffect(() => {
    if (user && product.data)
      void post("/events", { product_id: Number(id), kind: "view" }).catch(
        () => {},
      );
  }, [id, user, product.data]);
  if (product.isPending) return <Loading />;
  if (product.error) return <ErrorBox error={product.error} />;
  const p = product.data;
  return (
    <section className="section">
      <Link className="back" to="/products">
        ← Back to the collection
      </Link>
      <div className="detail">
        <Art product={p} />
        <div>
          <span className="eyebrow">A GOOD FIND FOR YOUR EVERYDAY</span>
          <h1>{p.product_name}</h1>
          <p className="price">{money(p.unit_price)}</p>
          <p>{p.description}</p>
          <p className="stock">
            {p.stock_quantity
              ? `${p.stock_quantity} available · Ready for your everyday`
              : "Currently out of stock"}
          </p>
          <label className="qty">
            Quantity
            <input
              type="number"
              min="1"
              max={Math.min(99, p.stock_quantity)}
              value={qty}
              onChange={(e) => setQty(Number(e.target.value))}
            />
          </label>
          <button
            className="button"
            disabled={
              !p.stock_quantity ||
              mutation.isPending ||
              qty < 1 ||
              qty > Math.min(99, p.stock_quantity)
            }
            onClick={() => (user ? mutation.mutate() : go("/login"))}
          >
            <ShoppingBag size={18} />{" "}
            {mutation.isPending ? "Adding…" : "Add to bag"}
          </button>
          {mutation.error && <ErrorBox error={mutation.error} />}{" "}
          {mutation.isSuccess && (
            <p role="status">
              <Check size={16} /> Added to your bag.{" "}
              <Link to="/cart">View bag →</Link>
            </p>
          )}
          <div className="detail-note">
            Thoughtfully picked. Clearly priced.
            <br />
            This is a portfolio demo; no online payment is collected.
          </div>
        </div>
      </div>
    </section>
  );
}
function BagItem({
  item,
  busy,
  change,
  remove,
}: {
  item: CartItem;
  busy: boolean;
  change: (id: number, qty: number) => void;
  remove: (id: number) => void;
}) {
  return (
    <article className="bag-item">
      <div>
        <Link to={`/products/${item.product_id}`}>
          <h2>{item.product_name}</h2>
        </Link>
        <p>{money(item.unit_price)} each</p>
        <button
          className="text-button"
          disabled={busy}
          onClick={() => remove(item.id)}
        >
          Remove {item.product_name}
        </button>
      </div>
      <label>
        Quantity for {item.product_name}
        <input
          aria-label={`Quantity for ${item.product_name}`}
          type="number"
          min="1"
          max={Math.min(99, item.stock_quantity)}
          value={item.quantity}
          disabled={busy}
          onChange={(e) => {
            const qty = Number(e.target.value);
            if (qty >= 1 && qty <= Math.min(99, item.stock_quantity))
              change(item.id, qty);
          }}
        />
      </label>
      <strong>{money(Number(item.unit_price) * item.quantity)}</strong>
    </article>
  );
}
export function Cart() {
  const cache = useQueryClient();
  const [confirm, setConfirm] = useState(false);
  const key = useRef<string | null>(null);
  const go = useNavigate();
  const cart = useQuery({
    queryKey: ["cart"],
    queryFn: () => send<CartData>("/cart"),
  });
  const edit = useMutation({
    mutationFn: ({ id, qty }: { id: number; qty?: number }) =>
      send(`/cart/items/${id}`, {
        method: qty === undefined ? "DELETE" : "PATCH",
        ...(qty === undefined
          ? {}
          : { body: JSON.stringify({ quantity: qty }) }),
      }),
    onSuccess: () => {
      key.current = null;
      void cache.invalidateQueries({ queryKey: ["cart"] });
    },
  });
  const order = useMutation({
    mutationFn: () => {
      key.current ??= crypto.randomUUID();
      return send<Order>("/orders", {
        method: "POST",
        headers: { "Idempotency-Key": key.current },
      });
    },
    onSuccess: (data) => {
      void cache.invalidateQueries();
      go(`/orders/${data.order_id}?placed=1`);
    },
  });
  if (cart.isPending) return <Loading />;
  if (cart.error) return <ErrorBox error={cart.error} />;
  if (!cart.data.items.length)
    return (
      <Empty
        title="Your bag is taking a breather"
        text="Find something useful, beautiful, or simply very you."
      />
    );
  return (
    <section className="section">
      <span className="eyebrow">GOOD FINDS, ALL TOGETHER</span>
      <h1 className="page-title">Your shopping bag</h1>
      <div className="bag-layout">
        <div>
          {cart.data.items.map((item) => (
            <BagItem
              key={item.id}
              item={item}
              busy={edit.isPending || order.isPending}
              change={(id, qty) => edit.mutate({ id, qty })}
              remove={(id) => edit.mutate({ id })}
            />
          ))}
          {edit.error && <ErrorBox error={edit.error} />}
        </div>
        <aside className="panel summary">
          <h2>Order summary</h2>
          <p>
            Delivery <strong>Free</strong>
          </p>
          <p className="total">
            Total <strong>{money(cart.data.total)}</strong>
          </p>
          <p>
            Demo cash on delivery. No card details required. Stock and prices
            are checked at checkout.
          </p>
          <button
            className="button"
            disabled={edit.isPending || order.isPending}
            onClick={() => setConfirm(true)}
          >
            Continue to checkout <ArrowRight size={17} />
          </button>
        </aside>
      </div>
      {confirm && (
        <Dialog
          title="Ready to make it yours?"
          close={() => {
            if (!order.isPending) setConfirm(false);
          }}
        >
          <p>
            Place a demo cash-on-delivery order for {money(cart.data.total)}. No
            real payment will be collected.
          </p>
          {order.error && <ErrorBox error={order.error} />}
          <button
            className="button"
            disabled={order.isPending}
            onClick={() => order.mutate()}
          >
            {order.isPending ? "Placing order…" : "Place order"}
          </button>
        </Dialog>
      )}
    </section>
  );
}
export function Orders() {
  const [page, setPage] = useState(1);
  const query = useQuery({
    queryKey: ["orders", page],
    queryFn: () => send<Page<Order>>(`/customers/me/orders?page=${page}`),
  });
  return (
    <section className="section narrow">
      <span className="eyebrow">FROM OUR COLLECTION TO YOUR EVERYDAY</span>
      <h1 className="page-title">Your orders</h1>
      {query.isPending ? (
        <Loading />
      ) : query.error ? (
        <ErrorBox error={query.error} />
      ) : !query.data.items.length ? (
        <Empty
          title="Your story starts here"
          text="Your first order will appear here."
        />
      ) : (
        <>
          {query.data.items.map((order) => (
            <article className="order-row" key={order.order_id}>
              <div>
                <Link to={`/orders/${order.order_id}`}>
                  <h2>{order.order_number}</h2>
                </Link>
                <p>
                  {new Date(order.order_date).toLocaleDateString()} ·{" "}
                  {order.items.length} items
                </p>
              </div>
              <span className="badge">{order.status}</span>
              <strong>{money(order.total)}</strong>
            </article>
          ))}
          <Pager {...query.data} set={setPage} />
        </>
      )}
    </section>
  );
}
export function OrderDetail() {
  const { id } = useParams();
  const query = useQuery({
    queryKey: ["order", id],
    queryFn: () => send<Order>(`/orders/${id}`),
  });
  if (query.isPending) return <Loading />;
  if (query.error) return <ErrorBox error={query.error} />;
  const o = query.data;
  return (
    <section className="section narrow">
      <span className="eyebrow">THANK YOU FOR STOPPING BY</span>
      <h1 className="page-title">Your order is in.</h1>
      <div className="panel">
        <h2>{o.order_number}</h2>
        <span className="badge">{o.status}</span>
        {o.items.map((i) => (
          <div className="order-row" key={i.product_id}>
            <span>
              {i.product_name} × {i.quantity}
            </span>
            <strong>{money(Number(i.unit_price) * i.quantity)}</strong>
          </div>
        ))}
        <p className="total">Total: {money(o.total)}</p>
        <p>No online payment was collected. This is a demo order.</p>
        <Link to="/orders">All orders →</Link>
      </div>
    </section>
  );
}
function Pick({ rec }: { rec: Rec }) {
  const ref = useRef<HTMLDivElement>(null);
  const impression = useRef<Promise<{ id: number }> | null>(null);
  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting) && !impression.current) {
          impression.current = post<{ id: number }>("/events", {
            product_id: rec.product_id,
            kind: "recommendation_impression",
          });
          void impression.current.catch(() => {});
          observer.disconnect();
        }
      },
      { threshold: 0.5 },
    );
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, [rec.product_id]);
  function click() {
    if (impression.current)
      void impression.current
        .then((e) =>
          post("/events", {
            product_id: rec.product_id,
            kind: "recommendation_click",
            impression_id: e.id,
          }),
        )
        .catch(() => {});
  }
  return (
    <div ref={ref}>
      <Card product={rec} reason={rec.reason} onClick={click} />
    </div>
  );
}
export function Recommendations() {
  const query = useQuery({
    queryKey: ["recommendations"],
    queryFn: () => send<Rec[]>("/customers/me/recommendations"),
  });
  return (
    <section className="section">
      <span className="eyebrow">A LITTLE LESS GUESSWORK</span>
      <h1 className="page-title">Picked with you in mind.</h1>
      <h2 className="sr-only">Your recommended products</h2>
      <p className="subhead">
        Inspired by similar shopping journeys. New here? Start with our
        community favorites.
      </p>
      {query.isPending ? (
        <Loading />
      ) : query.error ? (
        <ErrorBox error={query.error} />
      ) : query.data.length ? (
        <Grid>
          {query.data.map((rec) => (
            <Pick key={rec.product_id} rec={rec} />
          ))}
        </Grid>
      ) : (
        <Empty
          title="You’ve explored everything"
          text="We’ll have more ideas when new products arrive."
        />
      )}
    </section>
  );
}
