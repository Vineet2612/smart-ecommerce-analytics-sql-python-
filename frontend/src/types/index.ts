export interface Product {
  product_id: number;
  product_code: string;
  product_name: string;
  category_id: number;
  description: string | null;
  unit_price: string;
  stock_quantity: number;
  is_active: boolean;
  created_at: string;
}
export interface Category {
  category_id: number;
  category_name: string;
  description: string | null;
}
export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
}
export interface User {
  customer_id: number;
  first_name: string;
  last_name: string;
  email: string;
  city: string;
  state: string;
  role: "customer" | "admin";
}
export interface Token {
  access_token: string;
  user: User;
}
export interface CartItem {
  id: number;
  product_id: number;
  product_name: string;
  unit_price: string;
  quantity: number;
  stock_quantity: number;
}
export interface Cart {
  items: CartItem[];
  total: string;
}
export interface Order {
  order_id: number;
  order_number: string;
  status: string;
  order_date: string;
  total: string;
  items: {
    product_id: number;
    product_name: string;
    quantity: number;
    unit_price: string;
  }[];
}
export interface Rec extends Product {
  reason: string;
}
export interface Analytics {
  events: Record<string, number>;
  ctr: number;
  note: string;
}
