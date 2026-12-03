import { useState, type FormEvent } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { post } from "../api/client";
import { useAuth } from "../hooks/auth";
import { ErrorBox, Loading } from "../components/ui";
import type { Token } from "../types";
export function Login({ register = false }: { register?: boolean }) {
  const auth = useAuth();
  const go = useNavigate();
  const [form, setForm] = useState<Record<string, string>>({});
  const mutation = useMutation({
    mutationFn: () =>
      post<Token>(register ? "/auth/register" : "/auth/login", form),
    onSuccess: (data) => {
      auth.accept(data);
      go("/products");
    },
  });
  if (auth.user) return <Navigate to="/products" replace />;
  function submit(e: FormEvent) {
    e.preventDefault();
    mutation.mutate();
  }
  const fields = register
    ? ["first_name", "last_name", "email", "password", "city", "state"]
    : ["email", "password"];
  return (
    <section className="auth-page">
      <div>
        <span className="eyebrow">YOUR EVERYDAY, A LITTLE BETTER</span>
        <h1>
          {register ? "Make yourself at home." : "Good to see you again."}
        </h1>
        <p>
          Save your favorites in your bag, keep track of your orders, and
          discover something made for you.
        </p>
      </div>
      <form onSubmit={submit} className="panel">
        <h2>{register ? "Create an account" : "Welcome back"}</h2>
        {fields.map((name) => (
          <label key={name}>
            {name.replace("_", " ").replace(/^./, (c) => c.toUpperCase())}
            <input
              name={name}
              type={
                name === "password"
                  ? "password"
                  : name === "email"
                    ? "email"
                    : "text"
              }
              autoComplete={
                name === "password"
                  ? register
                    ? "new-password"
                    : "current-password"
                  : name === "email"
                    ? "email"
                    : name === "first_name"
                      ? "given-name"
                      : name === "last_name"
                        ? "family-name"
                        : name === "city"
                          ? "address-level2"
                          : "address-level1"
              }
              required
              minLength={name === "password" && register ? 10 : 1}
              maxLength={
                name === "password" ? 128 : name === "email" ? 255 : 80
              }
              value={form[name] || ""}
              onChange={(e) => setForm({ ...form, [name]: e.target.value })}
            />
          </label>
        ))}
        {register && (
          <p className="muted">
            Password: 10+ characters, with uppercase, lowercase, and a number.
          </p>
        )}
        {mutation.error && <ErrorBox error={mutation.error} />}
        <button className="button" disabled={mutation.isPending}>
          {mutation.isPending
            ? "Please wait…"
            : register
              ? "Create account"
              : "Sign in"}
        </button>
        <p>
          {register ? "Already here? " : "New to DailyNest? "}
          <Link to={register ? "/login" : "/register"}>
            {register ? "Sign in" : "Create an account"}
          </Link>
        </p>
      </form>
    </section>
  );
}
export function Profile() {
  const { user, ready } = useAuth();
  if (!ready) return <Loading />;
  if (!user) return <Navigate to="/login" replace />;
  return (
    <section className="section narrow">
      <span className="eyebrow">YOUR LITTLE CORNER</span>
      <h1 className="page-title">Hello, {user.first_name}.</h1>
      <div className="panel">
        <h2>Your profile</h2>
        <dl>
          <dt>Name</dt>
          <dd>
            {user.first_name} {user.last_name}
          </dd>
          <dt>Email</dt>
          <dd>{user.email}</dd>
          <dt>Location</dt>
          <dd>
            {user.city}, {user.state}
          </dd>
          <dt>Account</dt>
          <dd>{user.role}</dd>
        </dl>
        <Link to="/orders">View your orders →</Link>
        {user.role === "admin" && (
          <p>
            <Link to="/admin">Open admin workspace →</Link>
          </p>
        )}
      </div>
    </section>
  );
}
