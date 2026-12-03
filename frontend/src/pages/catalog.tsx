import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  ArrowUpRight,
  Sparkles,
  Truck,
  ShieldCheck,
  Search,
} from "lucide-react";
import { send } from "../api/client";
import { Card, Grid, Loading, ErrorBox, Empty, Pager } from "../components/ui";
import type { Page, Product, Category } from "../types";
export function Home() {
  const [sort, setSort] = useState("popularity");
  const cats = useQuery({
    queryKey: ["categories"],
    queryFn: () => send<Category[]>("/categories"),
  });
  const query = useQuery({
    queryKey: ["products", "home", sort],
    queryFn: () => send<Page<Product>>(`/products?sort=${sort}&size=4`),
  });
  return (
    <>
      <section className="hero">
        <div className="hero-copy">
          <span className="eyebrow">
            <span className="dot" /> THE DAILYNEST EDIT
          </span>
          <h1>
            At home with
            <br />
            your <em>everyday.</em>
          </h1>
          <p>
            Thoughtful finds for slow mornings, busy desks, and everything in
            between. Make the everyday feel a little more you.
          </p>
          <Link className="button" to="/products">
            Explore the collection <ArrowUpRight size={18} />
          </Link>
          <Link className="hero-note" to="/recommendations">
            Discover picks for you →
          </Link>
        </div>
        <div className="hero-art" aria-hidden="true">
          <span className="orbit" />
          <div className="desk-lamp">
            <div />
            <i />
          </div>
          <div className="cup">
            <i />
          </div>
          <div className="book book-one" />
          <div className="book book-two" />
          <span className="art-label">
            THE ART OF EVERYDAY <span>DailyNest</span>
          </span>
          <div className="hero-tag">
            <Sparkles size={18} />
            <span>
              A good find,
              <br />
              <strong>just for you.</strong>
            </span>
          </div>
        </div>
      </section>
      <section className="benefits" aria-label="Store features">
        <span>
          <Sparkles /> Picks that get you
        </span>
        <span>
          <ShieldCheck /> Secure account & checkout
        </span>
        <span>
          <Truck /> Demo cash on delivery
        </span>
      </section>
      <section
        className="section category-section"
        aria-labelledby="category-title"
      >
        <div className="section-head">
          <div>
            <span className="eyebrow">YOUR DAY, YOUR WAY</span>
            <h2 id="category-title">Find your corner.</h2>
          </div>
          <Link to="/products">
            Shop all <ArrowRight size={17} />
          </Link>
        </div>
        {cats.error && <ErrorBox error={cats.error} />}
        <div className="category-grid">
          {cats.data?.map((c, i) => (
            <Link
              className={`category-tile category-${i % 4}`}
              key={c.category_id}
              to={`/products?category=${c.category_id}`}
            >
              <span className="category-number">0{i + 1} / THE COLLECTION</span>
              <strong>{c.category_name}</strong>
              <span>
                Explore collection <ArrowUpRight size={18} />
              </span>
            </Link>
          ))}
        </div>
      </section>
      <section className="section">
        <div className="section-head">
          <div>
            <span className="eyebrow">WORTH A CLOSER LOOK</span>
            <h2>Everyday favorites</h2>
          </div>
          <Link to="/products">
            View the collection <ArrowRight size={17} />
          </Link>
        </div>
        <div
          className="edit-tabs"
          role="group"
          aria-label="Featured collection"
        >
          <button
            aria-pressed={sort === "popularity"}
            onClick={() => setSort("popularity")}
          >
            Popular picks
          </button>
          <button
            aria-pressed={sort === "newest"}
            onClick={() => setSort("newest")}
          >
            New arrivals
          </button>
        </div>
        {query.isPending ? (
          <Loading />
        ) : query.error ? (
          <ErrorBox error={query.error} />
        ) : query.data.items.length ? (
          <Grid>
            {query.data.items.map((p) => (
              <Card key={p.product_id} product={p} />
            ))}
          </Grid>
        ) : (
          <Empty
            title="The collection is on its way"
            text="Check back after demo data has been loaded."
          />
        )}
      </section>
      <section className="personal">
        <Sparkles size={35} />
        <div>
          <span className="eyebrow">LESS SCROLLING. MORE DISCOVERING.</span>
          <h2>Your next favorite is waiting.</h2>
          <p>
            Explore picks inspired by what you love, with a reason behind every
            recommendation.
          </p>
        </div>
        <Link className="button light" to="/recommendations">
          Find my picks <ArrowUpRight size={18} />
        </Link>
      </section>
    </>
  );
}
export function Catalog() {
  const [params, setParams] = useSearchParams();
  const text = params.get("q") || "";
  const [search, setSearch] = useState(text);
  useEffect(() => {
    setSearch(text);
  }, [text]);
  useEffect(() => {
    if (search === text) return;
    const timer = setTimeout(() => {
      setParams((old) => {
        const next = new URLSearchParams(old);
        if (search) next.set("q", search);
        else next.delete("q");
        next.delete("page");
        return next;
      });
    }, 350);
    return () => clearTimeout(timer);
  }, [search, text, setParams]);
  function change(key: string, value: string) {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value);
    else next.delete(key);
    if (key !== "page") next.delete("page");
    setParams(next);
  }
  const query = useQuery({
    queryKey: ["products", params.toString()],
    queryFn: () => send<Page<Product>>(`/products?${params}`),
  });
  const cats = useQuery({
    queryKey: ["categories"],
    queryFn: () => send<Category[]>("/categories"),
  });
  return (
    <section className="section">
      <span className="eyebrow">FIND YOUR EVERYDAY FAVORITES</span>
      <h1 className="page-title">
        {text ? `Results for “${text}”` : "The collection"}
      </h1>
      <p className="subhead">
        Useful things. Lasting favorites. All in one place.
      </p>
      <div className="filters">
        <label className="search-field">
          <span>Search products</span>
          <div>
            <Search size={18} />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="What are you looking for?"
            />
          </div>
        </label>
        <label>
          Category
          <select
            value={params.get("category") || ""}
            onChange={(e) => change("category", e.target.value)}
          >
            <option value="">All categories</option>
            {cats.data?.map((c) => (
              <option key={c.category_id} value={c.category_id}>
                {c.category_name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Min price
          <input
            type="number"
            min="0"
            value={params.get("low") || ""}
            onChange={(e) => change("low", e.target.value)}
          />
        </label>
        <label>
          Max price
          <input
            type="number"
            min="0"
            value={params.get("high") || ""}
            onChange={(e) => change("high", e.target.value)}
          />
        </label>
        <label>
          Sort by
          <select
            value={params.get("sort") || "newest"}
            onChange={(e) => change("sort", e.target.value)}
          >
            <option value="newest">Newest</option>
            <option value="popularity">Popular</option>
            <option value="price_asc">Price: low to high</option>
            <option value="price_desc">Price: high to low</option>
            <option value="relevance">Relevance</option>
          </select>
        </label>
        <label className="check">
          <input
            type="checkbox"
            checked={params.get("available") === "true"}
            onChange={(e) =>
              change("available", e.target.checked ? "true" : "")
            }
          />{" "}
          In stock
        </label>
      </div>
      {cats.error && <ErrorBox error={cats.error} />}
      <h2 className="sr-only">Products</h2>
      <div className="results-head">
        <span role="status">
          {query.data?.total ?? "…"} products to make your day
        </span>
        <button
          className="text-button"
          onClick={() => {
            setSearch("");
            setParams({});
          }}
        >
          Clear filters
        </button>
      </div>
      {query.isPending ? (
        <Loading />
      ) : query.error ? (
        <ErrorBox error={query.error} />
      ) : query.data.items.length ? (
        <>
          <Grid>
            {query.data.items.map((p) => (
              <Card key={p.product_id} product={p} />
            ))}
          </Grid>
          <Pager {...query.data} set={(p) => change("page", String(p))} />
        </>
      ) : (
        <Empty
          title="No finds just yet"
          text="Try another search or clear your filters."
        />
      )}
    </section>
  );
}
