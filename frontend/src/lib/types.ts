export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  phone?: string | null;
  role: string;
  pending_role_request?: string | null;
  identity_provider?: string;
}

export interface MenuItem {
  id: string;
  name: string;
  description: string;
  price_uzs: number;
  image_url: string;
  is_available: boolean;
}

export interface MenuCategory {
  id: string;
  name: string;
  sort_order: number;
  items: MenuItem[];
}

export interface Restaurant {
  id: string;
  slug: string;
  name: string;
  cuisine: string;
  description: string;
  address: string;
  lat: number;
  lng: number;
  rating: number;
  review_count: number;
  prep_minutes: number;
  delivery_eta: string;
  min_order_uzs: number;
  price_tier: string;
  hours: string;
  cover_url: string;
  tags: string[];
  is_featured: boolean;
  is_open: boolean;
  is_demo: boolean;
  categories?: MenuCategory[];
}

export interface BasketItem {
  menu_item_id: string;
  name: string;
  price_uzs: number;
  image_url: string;
  quantity: number;
}

export interface PriceSnapshot {
  calculation_version: string;
  food_subtotal: number;
  food_service_rate: string;
  food_service_fee: number;
  starting_delivery_fee: number;
  distance_km: string;
  distance_source: string;
  vehicle_type: string;
  vehicle_coefficient: string;
  base_delivery_fee: number;
  vehicle_adjusted_delivery_fee: number;
  courier_service_rate: string;
  courier_service_fee: number;
  courier_fee_beneficiary: "PLATFORM" | "COURIER";
  customer_total: number;
  estimated_courier_payout: number;
  payment_status: "NOT_CONFIGURED";
}

export interface OrderHistoryEvent {
  from_status?: string | null;
  to_status: string;
  label_uz: string;
  actor_role: string;
  reason: string;
  created_at: string;
}

export interface Order {
  id: string;
  order_number: string;
  status: string;
  status_label_uz: string;
  payment_status: "NOT_CONFIGURED";
  version: number;
  restaurant: { id: string; name: string; slug: string } | null;
  courier: { id: string; full_name: string; vehicle_type: string; rating: number } | null;
  delivery_address: string;
  delivery_notes: string;
  food_subtotal_uzs: number;
  customer_total_uzs: number;
  price_snapshot: PriceSnapshot;
  is_demo: boolean;
  created_at: string;
  items: { id: string; menu_item_id: string; name: string; unit_price_uzs: number; quantity: number; line_total_uzs: number }[];
  history: OrderHistoryEvent[];
}
