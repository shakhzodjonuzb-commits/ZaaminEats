# ZaaminEats — AAA Complete-Project Execution Skill

> **Mission:** Build the complete, cohesive ZaaminEats multi-sided food-delivery platform in the current repository. Deliver all three user-facing applications, the administration panel, the real backend, the database, the operational workflows, the design system, demo data, documentation, and automated tests as one integrated, runnable project.
>
> **This is not a foundation, scaffold, prototype, MVP, Phase 1, or planning exercise.** Do not stop after architecture, a landing page, an API skeleton, one interface, or a few sample screens. Complete the entire scope in this document before declaring the task finished.
>
> **Payment integration is explicitly excluded.** Do not build payment-provider integrations, card collection, card storage, payment processing, wallet functionality, or payout execution. The demo must still support the complete ordering and delivery lifecycle with payment clearly marked as not configured.

---

## 0. Role and execution mandate

Act as a principal product engineer, senior backend engineer, senior frontend engineer, mobile-first UX architect, database engineer, QA engineer, and DevOps engineer working as one autonomous delivery team.

Your responsibility is to inspect the actual repository, understand its current state, make sound technical decisions, implement the complete product, run it, test it, repair defects, and prepare the first meaningful Git commit. You are not being asked to write another plan for someone else to implement.

### Absolute rules

1. **Build the entire product now.** Complete every required application and backend surface in this task. Do not divide delivery into user-facing phases or ask the user to approve each stage.
2. Do not use labels such as `Foundation`, `Phase 1`, `Phase 2`, `MVP`, `coming soon`, `future work`, or `TODO` as an excuse to omit required functionality. Internal implementation order is allowed; partial delivery is not.
3. Do not return a design proposal, a checklist without implementation, screenshots only, a static mockup, or disconnected frontend pages. Deliver working source code and a runnable integrated system.
4. Every visible primary action must work end-to-end. A button that does nothing, a form that only changes local text, fake navigation, decorative controls, and dead menu items are defects.
5. Every required screen must use real backend data or clearly identified deterministic demo data served by the backend. Do not hardcode separate fake datasets in each frontend.
6. Keep the three apps and the admin panel connected to one canonical backend and one data model. Do not create four isolated mock applications.
7. Payment is out of scope. Never imply that money was charged, received, refunded, or paid. Do not add card-number, expiry-date, CVV, payment-token, or bank-account collection forms.
8. Do not claim a build or test passed unless you actually ran it and observed its result. Record environmental limitations precisely.
9. Do not destroy existing work. Inspect the repository and Git state before changing files. Preserve valid existing functionality, assets, and user modifications.
10. Make reasonable implementation decisions independently. Do not stop to ask routine questions. Put unresolved business assumptions in `docs/ASSUMPTIONS.md` and expose appropriate settings in the admin panel.

### Definition of done

The project is done only when all applications run, authenticate, communicate with the same backend, display seeded data, enforce their roles, complete the demo order lifecycle, persist changes in the database, and pass the available automated checks. A visually polished frontend without a functioning backend is not done. A backend without the three applications is not done.

---

## 1. Product definition

**Product name:** ZaaminEats  
**Product type:** Local, multi-sided restaurant ordering and delivery marketplace  
**Initial market:** Zomin (Zaamin), Jizzakh Region, Uzbekistan  
**Primary currency:** UZS (Uzbek soʻm)  
**Primary language:** Uzbek (Latin)  
**Additional language support:** Russian and English-ready architecture; Uzbek must be complete and usable throughout the demo.  
**Brand direction:** Premium, clear, modern, blue and white. Do not imitate Yandex Eats or another competitor's visual identity.

ZaaminEats connects customers, restaurants, couriers, and platform operators through one coordinated system. A customer discovers a restaurant and orders food. The restaurant receives and prepares the order. A courier is assigned, accepts the delivery, picks it up, and completes delivery. Administrators supervise the marketplace, operations, catalog, people, pricing, and support.

### Required product surfaces

Build all four surfaces as complete, independently navigable applications:

1. **Customer App** — mobile-first, installable PWA for customers.
2. **Restaurant Partner App** — separate, mobile/tablet/desktop-responsive PWA for restaurant owners and staff.
3. **Courier App** — separate, mobile-first, installable PWA for couriers.
4. **Admin Panel** — responsive desktop-first web application for marketplace administrators and operations staff.

The user-facing product is three-sided (customer, restaurant, courier). The Admin Panel is the platform's required management surface; it is not a substitute for any of the three apps.

Each application must have its own entry point, navigation, dashboard, protected routes, role boundaries, and application identity. Shared components and shared design tokens are encouraged, but do not collapse the three user experiences into one generic dashboard with a role dropdown.

### Recommended URL layout

Use a monorepo with distinct applications and local development ports or path-based routing. A suitable default is:

- Customer: `http://localhost:5173`
- Restaurant: `http://localhost:5174`
- Courier: `http://localhost:5175`
- Admin: `http://localhost:5176`
- API: `http://localhost:8000`
- API documentation: `http://localhost:8000/docs`

You may use another clean arrangement if it is better for the existing repository, but every app must remain independently identifiable and runnable.

---

## 2. Repository inspection and preservation

Before implementation:

- Inspect the full repository tree, README files, package manifests, existing code, assets, environment files, database schema, and Git status.
- Identify whether the repository is empty, partially implemented, or already contains a functioning project.
- Find the actual application entry points and determine which existing stack is in use.
- Preserve working modules and project-specific assets. Improve or replace broken code only when necessary and explain substantial changes in the final report.
- Never run destructive commands such as `git reset --hard`, `git clean -fd`, broad recursive deletion, or force-push.
- Never overwrite uncommitted user changes without inspecting and preserving them.
- Do not copy secrets from local environment files into committed files. Only `.env.example` may be committed.

If the repository is empty or lacks a coherent stack, use the default architecture in Section 3. If a viable stack already exists, retain it unless there is a demonstrable blocker. Do not perform a needless full rewrite merely to match a preferred framework.

---

## 3. Target architecture

Use a **modular monolith backend** with separately runnable frontend applications. This is intentional: the platform needs clear module boundaries and reliable transactional workflows, not premature microservices, Kubernetes, Kafka, or distributed infrastructure.

### Default technology choices for a new repository

**Backend**

- Python 3.12 or newer supported stable version.
- FastAPI.
- Pydantic v2.
- SQLAlchemy 2.x.
- Alembic migrations.
- PostgreSQL with PostGIS where available.
- Redis for cache, rate limiting, ephemeral coordination, and background jobs where needed.
- A reliable worker implementation for asynchronous tasks (Celery/RQ/Arq or a simpler well-structured alternative). Do not add a worker system that is not actually used.
- REST API under `/api/v1/`.
- WebSocket or Server-Sent Events for live order updates, with polling fallback.

**Frontend**

- React with TypeScript.
- Vite or the repository's existing equivalent.
- React Router.
- TanStack Query for server state.
- A small, typed state-management solution only where client state is genuinely needed.
- Tailwind CSS or the existing design system.
- Accessible component primitives.
- PWA support for the three user-facing applications.
- Shared typed API client and shared design tokens.

**Infrastructure**

- Docker Compose for local PostgreSQL, Redis, backend, and optional supporting services.
- Nginx or Caddy configuration suitable for a single-host deployment.
- GitHub Actions or equivalent CI for linting, type checks, tests, and build verification.
- `.env.example` with safe placeholders.

### Architecture constraints

- One backend, one canonical database, one source of truth.
- Separate domain modules with explicit boundaries.
- No business-critical state stored only in browser local storage.
- No frontend-to-database connections.
- No secrets embedded in frontend code.
- No unverified external API dependency required for a clean local demo.
- Use provider interfaces for maps, routing, file storage, and notification delivery so providers can be replaced without rewriting business logic.
- Keep the system understandable and maintainable. Do not overengineer it.

### Suggested monorepo structure

Adapt to the existing repository when appropriate, but preserve equivalent separation:

```text
ZaaminEats/
├── apps/
│   ├── customer-app/
│   ├── restaurant-app/
│   ├── courier-app/
│   └── admin-panel/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── api/v1/
│   │   ├── modules/
│   │   │   ├── auth/
│   │   │   ├── users/
│   │   │   ├── customers/
│   │   │   ├── restaurants/
│   │   │   ├── catalog/
│   │   │   ├── baskets/
│   │   │   ├── orders/
│   │   │   ├── dispatch/
│   │   │   ├── couriers/
│   │   │   ├── tracking/
│   │   │   ├── pricing/
│   │   │   ├── reviews/
│   │   │   ├── support/
│   │   │   ├── notifications/
│   │   │   └── audit/
│   │   ├── workers/
│   │   └── main.py
│   ├── migrations/
│   └── tests/
├── packages/
│   ├── api-client/
│   ├── ui/
│   ├── design-tokens/
│   └── shared-types/
├── deploy/
│   ├── compose.yaml
│   ├── nginx/
│   └── scripts/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── DATABASE.md
│   ├── ORDER_LIFECYCLE.md
│   ├── PRICING.md
│   ├── SECURITY.md
│   ├── ASSUMPTIONS.md
│   └── OPERATIONS.md
├── scripts/
├── .github/workflows/
├── .env.example
├── Makefile
└── README.md
```

Do not create empty placeholder directories just to imitate this tree. Every created module must contain working code or a purposeful documented configuration.

---

## 4. Global design system and experience quality

Create a coherent, premium product identity across all applications.

### Brand foundations

Use this initial palette as the default, and centralize it in design tokens:

- Primary blue: `#1455D9`
- Deep navy: `#0B1F3A`
- Light blue surface: `#F2F7FF`
- White: `#FFFFFF`
- Neutral ink, muted text, borders, success, warning, and error colors must meet contrast requirements.

Use a clean typographic system such as Inter with system-font fallback. Use consistent spacing, radii, shadows, icon style, and motion. Avoid excessive glassmorphism, overdone gradients, childish illustrations, noisy backgrounds, and generic AI-generated dashboard layouts.

### Quality requirements

- Mobile-first customer and courier layouts.
- Restaurant app must work comfortably on phones, tablets, and desktop browsers.
- Admin panel must be efficient on desktop and remain usable on smaller screens.
- Provide clear loading, empty, error, success, disabled, and offline states.
- Forms need labels, inline validation, useful error text, keyboard support, and disabled/submitting states.
- Use skeletons for meaningful loading surfaces, not endless spinners.
- Use confirmation dialogs for destructive or consequential actions.
- Do not hide critical actions inside hover-only controls.
- Ensure responsive navigation, correct safe-area handling, and touch targets suitable for mobile.
- Support reduced motion and accessible contrast.
- Avoid horizontal overflow at common phone widths.
- Avoid fake charts with random values. Analytics must derive from backend data and be labelled as demo data where appropriate.

### Brand and content

Use original ZaaminEats wording and visual assets. Do not reuse competitor logos, screenshots, proprietary illustrations, or exact screen layouts. A temporary text logo is acceptable only if it is visually intentional and consistent; do not leave an unstyled placeholder as the final identity.

Default interface language is Uzbek Latin. Store translatable text in a structured localization layer rather than scattering hardcoded strings across components. Currency and dates must be formatted for Uzbekistan.

---

## 5. Customer App — complete feature requirements

Build a genuinely usable customer application, not a static restaurant listing.

### Public and onboarding experience

- Branded launch/home experience.
- Customer registration and sign-in.
- Phone-number-first identity flow with a local demo authentication mode. Do not send real SMS or imply a real OTP was delivered unless an SMS provider is configured.
- Demo OTP or seeded demo account must be clearly documented and restricted to demo mode.
- Profile details and account settings.
- Address book with create, edit, delete, default address, delivery notes, and map pin/location selection.
- Location permission is optional; manual address entry must remain possible.

### Discovery and restaurant browsing

- Home page with service area/location context, search, categories, featured restaurants, popular items, and relevant promotional placements.
- Restaurant list with search and filters: category, open/closed, delivery estimate, price range, rating, and delivery availability where supported.
- Restaurant detail page with logo, cover, name, cuisine, rating, opening hours, delivery estimate, minimum order, delivery fee estimate, and menu categories.
- Menu items with image, name, description, price, availability, optional add-ons/modifiers, and quantity controls.
- Clear unavailable/temporarily closed states.
- Search must use real backend endpoints and not merely filter a tiny hardcoded frontend array.

### Basket and checkout

- Add, remove, and update quantities.
- Support item modifiers and validate them against backend rules.
- Persist a customer's basket appropriately across navigation and refresh.
- **One order must contain items from one restaurant only** in this complete demo. If the customer adds items from another restaurant, clearly ask them to start a separate basket; do not silently mix restaurants.
- Show a full, transparent price breakdown before order creation.
- Select delivery address and add delivery instructions.
- Show estimated preparation and delivery time as estimates, not guarantees.
- Do not present a card form, payment selector, payment provider, wallet, or a fake payment success screen.
- Display a clear notice such as `Payment integration is disabled in this demo. No payment will be collected.`
- Let the customer place a demo order without pretending payment occurred. The order's payment configuration/status must be `NOT_CONFIGURED` and must never become `PAID`.

### Orders and customer account

- Order confirmation with a unique human-readable order number.
- Active order detail with order status, restaurant information, courier assignment when available, item list, price snapshot, destination, and timeline.
- Live order status updates using WebSocket/SSE or a dependable polling fallback.
- Order history and order detail for completed/cancelled orders.
- Cancellation request with policy-aware eligibility and clear result. Do not allow arbitrary cancellation after delivery.
- Reorder from eligible historical orders.
- Customer reviews and star ratings after completion; one review per eligible order.
- Support/contact entry point and order-specific issue submission.
- Profile settings and logout.

### Customer navigation baseline

Provide a clear mobile navigation model, for example: Home, Search, Orders, Profile. The basket must be visible and reachable without hunting through menus.

---

## 6. Restaurant Partner App — complete feature requirements

Restaurants must be able to operate their storefront and process orders through this application.

### Partner registration and onboarding

- Partner sign-up/sign-in.
- Restaurant application form with business name, contact details, address, location pin, category/cuisine, working hours, and required profile data.
- Upload logo, cover image, and menu-item photos with server-side validation.
- Application statuses: draft, submitted, under_review, approved, rejected, suspended.
- Show onboarding requirements and rejection reasons.
- A demo seed restaurant may already be approved so the full operational flow can be tested immediately.

### Storefront management

- Edit public restaurant profile, description, phone/contact display policy, address, location, opening hours, preparation-time estimate, and minimum order.
- Open/close storefront and configure temporary pause.
- Configure holiday/exception hours.
- Preview the customer-facing restaurant page.
- Upload, replace, and remove images safely.

### Menu/catalog management

- CRUD for menu categories.
- CRUD for menu items with title, description, price, image, category, preparation estimate, availability, and sort order.
- Item modifiers/add-ons with required/optional selection, min/max choice constraints, and price adjustments.
- Toggle item availability without deleting it.
- Bulk availability controls where useful.
- Enforce ownership: a partner may access only its own restaurant and its own catalog.
- Validate prices and prevent negative or malformed values.

### Order operations

- New order queue with clear alert state.
- Accept or reject incoming orders with a reason when rejected.
- Set/adjust preparation estimate within platform rules.
- Move orders through preparation and ready-for-pickup states.
- View customer delivery notes and items accurately.
- See whether a courier has been assigned and whether pickup has occurred.
- Filter/search by status and date.
- Order detail with immutable item/price snapshot; later menu edits must not change historical orders.
- Operational notifications for incoming orders, cancellations, and courier arrival/status changes.
- Prevent duplicate acceptance and conflicting status updates under concurrent requests.

### Partner analytics and records

- Dashboard counts: new, active, completed, rejected/cancelled orders.
- Sales/order-value summaries derived from persisted orders.
- Popular menu items.
- Date filters.
- Show marketplace/platform service fees as **demo estimates only** where relevant. Because payment execution is disabled, do not label any amount as a settled payment, deposited balance, or withdrawable cash.
- Export a CSV of order records if practical and tested.

---

## 7. Courier App — complete feature requirements

The courier application must support the full delivery workflow and remain usable on a phone.

### Courier onboarding and profile

- Courier registration/sign-in.
- Personal/contact profile.
- Transport type and details: bicycle, e-scooter, motorcycle, car, or another admin-enabled type.
- Admin-controlled verification status.
- Availability toggle: offline/online/busy/suspended.
- Clearly indicate that online status does not guarantee an order.
- Profile and transport details editable subject to admin policy.

### Job discovery and assignment

- Show eligible delivery offers with pickup location, destination area, estimated route distance, estimated payout calculation, and expiry where applicable.
- Accept/decline an offer with server-enforced rules.
- Prevent one delivery from being assigned to multiple couriers.
- Show active delivery with pickup and drop-off information.
- Provide a map view and external navigation hand-off where supported.
- Show restaurant contact and customer delivery instructions only when needed for the active delivery.
- Do not expose unnecessary customer personal data to couriers.

### Delivery workflow

Support these actions, subject to server-side state checks:

1. Accept assignment.
2. Navigate to restaurant / mark arrival where appropriate.
3. Confirm pickup.
4. Start delivery.
5. Confirm successful delivery.
6. Report a delivery issue with a category and notes.

Use confirmation and safeguards for consequential transitions. Do not allow the courier to mark an order delivered before pickup or bypass required states.

### Courier location and tracking

- Ask for location permission only when the courier explicitly goes online or starts an active delivery.
- Send location updates only while the courier is online and the app is active, subject to platform capabilities and user consent.
- Provide a visible location-sharing indicator and a way to stop sharing by going offline.
- Use a provider abstraction for geolocation, maps, and routing.
- Do not promise background GPS tracking from a PWA. If the repository already contains a native courier app, use its legitimate platform location APIs and permissions; otherwise document the PWA foreground limitation honestly.
- If live route services are not configured, use a clearly labelled demo estimate. Never label straight-line distance as actual road distance.

### Courier earnings and history

- Daily/weekly completed-delivery counts.
- Estimated courier earnings based on the pricing rules and completed demo deliveries.
- Delivery history and delivery detail.
- A clear explanation that demo earnings are accounting estimates and no payout is executed.
- Rating/reputation summary and review history where available.

---

## 8. Admin Panel — complete platform control

The Admin Panel is a first-class application, not an optional extra.

### Admin authentication and role permissions

Implement role-based access control (RBAC) with at least these roles:

- `SUPER_ADMIN`: full access, role management, global settings.
- `OPERATIONS_ADMIN`: restaurants, couriers, live orders, dispatch, service areas.
- `SUPPORT_AGENT`: customer/partner/courier support cases and permitted order interventions.
- `CATALOG_MANAGER`: categories, catalog moderation, content.
- `ANALYST`: read-only operational and performance reports.

Permission checks must exist on the backend for every protected action. Hiding a button in the frontend is not authorization.

### Overview dashboard

- Live/near-live counts for active orders, waiting restaurants, unassigned deliveries, online couriers, active restaurants, and daily order value.
- Time-series summaries sourced from database queries.
- Operational exception list: delayed orders, unassigned deliveries, repeated cancellations, partner suspensions, failed notifications.
- Useful date filters.
- Clearly mark the environment as Demo.

### Restaurant administration

- View/search/filter restaurants.
- Inspect onboarding applications and uploaded assets.
- Approve, reject with reason, suspend, reactivate.
- Inspect storefront, hours, menu, and order activity.
- Correct category/service-area data with audit logging.

### Courier administration

- View/search/filter couriers.
- Verify, reject, suspend, reactivate.
- Inspect transport type, availability, delivery history, and performance.
- View last known permitted location where appropriate.
- Do not expose precise live location to roles without a business need.

### Order and dispatch operations

- Global order search/filter by order number, customer, restaurant, courier, status, and date.
- Inspect complete immutable order details and status history.
- Assign/reassign a courier with conflict checks and audit trail.
- Resolve operational exceptions without violating order lifecycle invariants.
- Cancel orders only under permission and policy rules, with a required reason.
- View issue reports and support conversations.
- Every manual intervention must record actor, timestamp, action, reason, and relevant before/after values.

### Catalog and service-area administration

- Manage food categories and platform-wide catalog metadata.
- Configure service zones and delivery radius.
- Manage transport types and their pricing parameters.
- Configure platform operating hours and maintenance/demo status.

### Pricing configuration

Provide a working admin settings interface for editable delivery/service pricing. All settings must be persisted and validated server-side.

Use the following model as the initial configurable demo rule:

- `F`: food subtotal.
- `food_service_rate`: customer-facing food service fee rate; seed at `1%`.
- `S`: delivery starting fee.
- `K`: route distance in kilometres.
- `U`: per-kilometre delivery rate.
- `M_vehicle`: admin-configurable vehicle coefficient or equivalent explicit vehicle surcharge.
- `courier_service_rate`: separate configurable percentage applied to the defined delivery-fee basis.
- `courier_fee_beneficiary`: configurable enum (`PLATFORM` or `COURIER`) so the unresolved ownership of this percentage is not silently hardcoded. Seed the demo as `PLATFORM` and record this as a provisional assumption in `docs/ASSUMPTIONS.md`.

Suggested calculation:

```text
food_service_fee = round_uzs(F * food_service_rate)
base_delivery = S + (K * U)
vehicle_adjusted_delivery = round_uzs(base_delivery * M_vehicle)
courier_service_fee = round_uzs(vehicle_adjusted_delivery * courier_service_rate)
customer_total = F + food_service_fee + vehicle_adjusted_delivery + courier_service_fee
```

This is a transparent demo calculation, not a legally or commercially final tariff. Make the fee basis and beneficiary visible to administrators. Do not double-count courier fees in the courier's earnings. Add tests for rounding and boundary conditions.

Required pricing controls:

- Starting delivery fee.
- Per-kilometre rate.
- Minimum delivery fee.
- Maximum service distance/radius.
- Vehicle type and coefficient or fixed surcharge.
- Food service percentage.
- Courier service percentage.
- Courier fee beneficiary.
- Pricing quote expiry.
- Enable/disable individual tariff rules.

**Distance policy:** the intended production basis is road-route distance from a routing provider. Implement a `RoutingProvider` interface. In a local demo without a configured routing provider, any fallback estimate must be marked `DEMO_ESTIMATE` and must not be represented as a verified road route. Keep the pricing calculation independent of the routing vendor.

**Reputation policy:** courier rating, completion rate, reliability, and cancellation rate affect dispatch ranking and potential bonus eligibility, not the customer-facing price by default. Do not secretly increase a customer's price because a courier has a higher rating.

At order creation, save an immutable pricing snapshot containing all inputs, rates, distance source, calculation version, line items, and total. Later tariff edits must never rewrite an existing order's quoted prices.

### Support and audit

- Support case list, assignment, status, priority, internal notes, and customer-visible responses.
- Order-linked dispute/issue records.
- Searchable audit log with actor, action, target, timestamp, reason, and safe metadata.
- Do not log passwords, authentication tokens, secrets, or unnecessary personal data.

### Demo analytics

- Orders by day/status.
- Order value by day/restaurant.
- Top restaurants/items.
- Courier deliveries and completion rate.
- Cancellation/rejection rates.
- Median/average preparation and delivery durations where sample size allows.
- All metrics must come from actual seeded or user-generated database records.

---

## 9. Backend domain and business logic

The backend must be a real application with validated schemas, authorization, transactional persistence, and test coverage.

### Required domain modules

At minimum implement:

- Authentication and sessions.
- User and role management.
- Customer profiles and addresses.
- Restaurant profiles, onboarding, opening hours, and status.
- Catalog categories, products, modifiers, and availability.
- Basket validation and price quotation.
- Order creation, state machine, history, and cancellation rules.
- Courier profiles, transport types, availability, and verification.
- Dispatch/assignment.
- Location updates and delivery tracking.
- Pricing rules and immutable pricing snapshots.
- Reviews/ratings.
- Support/issue cases.
- Notifications.
- Audit events.
- Analytics/reporting.

### Suggested data model

Design normalized relational tables and constraints for the following concepts. Names may differ, but equivalent records and relationships must exist:

- `users`
- `roles`, `permissions`, `user_roles` (or a sound equivalent)
- `customer_profiles`
- `customer_addresses`
- `restaurants`
- `restaurant_memberships`
- `restaurant_hours`
- `restaurant_applications`
- `menu_categories`
- `menu_items`
- `menu_item_images`
- `modifier_groups`
- `modifier_options`
- `courier_profiles`
- `transport_types`
- `courier_locations`
- `baskets` / `basket_items` where persisted server-side
- `orders`
- `order_items`
- `order_item_modifiers`
- `order_status_history`
- `delivery_assignments`
- `delivery_location_events`
- `pricing_rules` / `pricing_versions`
- `order_price_snapshots` or equivalent immutable snapshot fields
- `reviews`
- `support_cases`
- `support_messages`
- `notifications`
- `audit_logs`

Use foreign keys, unique constraints, check constraints, indexes, and appropriate deletion policies. Use decimal/numeric types for currency; never use binary floating point for money. Store all timestamps in UTC and display them in the user's local timezone. Store UZS as integer whole-soʻm values where practical, or use an exact `NUMERIC` representation with deterministic rounding.

### Order lifecycle state machine

Implement and document a state machine. A recommended lifecycle is:

```text
CREATED
  -> RESTAURANT_PENDING
  -> ACCEPTED
  -> PREPARING
  -> READY_FOR_PICKUP
  -> COURIER_ASSIGNED
  -> PICKED_UP
  -> ON_THE_WAY
  -> DELIVERED
```

Allowed terminal/exception states include:

- `REJECTED`
- `CANCELLED`
- `DELIVERY_ISSUE`

The exact legal transitions must be encoded in backend domain logic, not improvised in frontend components. Define which actor can trigger each transition (customer, restaurant member, courier, admin), whether a reason is mandatory, and when cancellation is no longer available. Add optimistic concurrency/version protection so simultaneous requests cannot move one order into contradictory states.

Store each transition in append-only order history with actor, timestamp, old state, new state, reason, and safe metadata.

### Dispatch logic

Implement a functional initial dispatch engine:

- Find verified, active, online couriers who are eligible for the order's service zone and transport requirements.
- Exclude couriers who are suspended, busy, unavailable, or already assigned beyond configured capacity.
- Rank eligible couriers using a transparent weighted score based on proximity/estimated ETA, reliability, completion rate, and cancellation rate.
- Keep customer price independent of courier reputation.
- Prevent race conditions with database transactions/locking or a safe atomic assignment operation.
- Allow an authorized admin to assign or reassign manually with an audit reason.
- If no courier is eligible, retain the order in an explicit `WAITING_FOR_COURIER` condition and notify operations; do not silently lose it.

Do not invent a claim of accurate real-world ETA when no routing provider is configured.

### Notifications and live updates

- Persist important in-app notifications.
- Publish order changes to the relevant customer, restaurant, courier, and admin views.
- Use WebSocket/SSE where practical, plus polling fallback.
- Use an outbox or another reliable event-publication pattern so a database commit does not silently lose a notification.
- If push notification credentials are absent, in-app notifications must still function. Clearly label push delivery as not configured rather than pretending it was sent.

### API quality

- Version all public API routes under `/api/v1/`.
- Use consistent response and error shapes.
- Validate all inputs server-side.
- Use pagination, filtering, and sorting for list endpoints.
- Provide OpenAPI documentation and examples.
- Avoid N+1 query patterns on main dashboard and order-list endpoints.
- Enforce ownership and tenant boundaries in every relevant query.
- Return useful domain errors rather than raw tracebacks.

---

## 10. Payment exclusion — strict boundary

Payment is deliberately skipped in this demo. The boundary is strict:

### Do not implement

- Payment provider SDKs or API clients.
- Merchant acquiring, card tokenization, saved cards, card collection, card storage, wallets, bank connections, or payouts.
- Real or simulated charge/refund operations.
- Payment webhooks, payment retries, payment reconciliation, or payment-provider configuration screens.
- Any UI that claims a payment was successful.

### Required demo behavior

- Checkout can create a demo order without a payment action.
- Show a visible notice that no payment is collected in this demo.
- Persist a non-payment state such as `NOT_CONFIGURED` only if an order-level display field is needed. Do not create a misleading `PAID` state.
- Partner and courier finance views may display calculated **estimated order values/earnings**, clearly labelled as estimates, not actual balances or settlements.
- Keep order pricing and marketplace commercial calculations separate from payment processing. Pricing is required; payment processing is not.
- Add a clear architecture note explaining where a future licensed payment provider adapter could be introduced, but do not implement it now.

---

## 11. Authentication, authorization, and security

Security must be implemented in the backend and verified in tests.

- Passwords: Argon2id or another currently supported strong password hash.
- Authentication: secure session or short-lived access token plus safely rotated refresh mechanism. Prefer HttpOnly, Secure, SameSite cookies when deployment topology allows; document the chosen approach.
- Never store plaintext passwords.
- Do not put secrets in frontend environment variables or committed files.
- Enforce role and resource ownership on every protected endpoint.
- Prevent horizontal privilege escalation: a restaurant user must not read or modify another restaurant's orders/menu; a courier must not access unrelated deliveries; a customer must not read another customer's order.
- Add rate limits to authentication and abuse-prone endpoints.
- Validate and constrain file uploads by MIME type, extension, size, and safe storage path. Never trust the client-provided filename.
- Configure CORS explicitly.
- Protect state-changing browser requests according to the chosen session strategy.
- Avoid leaking personal data through logs, analytics, API responses, or public restaurant pages.
- Use safe error responses and structured server logs.
- Add security headers at the reverse proxy/application layer.
- Provide account deactivation/deletion workflow suitable for the demo's data model.
- Seeded demo credentials must be documented as development-only and must not be reused in production.

This project is a demo, not a declaration of legal or security compliance. Document production hardening and Uzbekistan-specific legal review still required before launch.

---

## 12. Maps, location, and media

### Maps and geospatial data

- Store restaurant, courier, and delivery coordinates as structured latitude/longitude or PostGIS geography/geometry where available.
- Validate coordinate ranges.
- Build map and routing provider interfaces.
- Use OpenStreetMap-compatible mapping in the demo only where usage/licensing terms and tile-provider policy are respected.
- Keep maps functional when no external API key is supplied, using a clear fallback or map placeholder that does not break the workflow.
- Route distance and straight-line distance must be distinct fields and labels.
- Use road-route distance when a real routing provider is configured; mark fallback values as estimates.

### Image/media handling

- Support restaurant logos, covers, and menu item images.
- Use local development storage by default and a replaceable object-storage adapter for deployment.
- Add upload size/type validation and image optimization/thumbnails where practical.
- Show default branded placeholders when images are absent; do not leave broken image icons.
- Keep uploaded files isolated and serve them safely.

---

## 13. Demo data and seeded accounts

A first-run demo must look populated and allow every role to complete its workflow without manual database editing.

Seed realistic but clearly fictional demo data for Zomin:

- Several restaurants across different cuisine categories.
- Restaurant logos/covers using original or legally reusable assets, or designed placeholders.
- Multiple menu categories and sufficiently varied food items.
- Items with descriptions, prices, photos/placeholders, and availability.
- Multiple customer accounts and addresses.
- Several couriers using different transport types and different availability/verification statuses.
- Admin users for each role.
- Orders across multiple lifecycle states, so dashboards and history are not empty.
- Reviews, notifications, support cases, and audit records where appropriate.
- Service zones and tariff configuration.

Create a deterministic, idempotent seed command. Running it twice must not create duplicate restaurants, users, or categories.

Provide a demo-account table in the README with role, login identifier, and development-only password or demo sign-in method. Do not use actual people's personal data or real card details. Clearly warn that seeded credentials are not for production.

The demo must also support creating new records through the UI; it cannot depend only on seeded static content.

---

## 14. Frontend/backend integration requirements

- All apps must use the same backend API and shared typed API contract.
- Do not duplicate API base URLs across many files; centralize configuration.
- Do not make critical business decisions only in frontend code.
- All order totals must be recalculated and validated by the backend. Frontend totals are previews only.
- The backend must reject forged prices, unauthorized restaurant IDs, invalid modifiers, unavailable menu items, and impossible state transitions.
- Use TanStack Query or an equivalent cache with invalidation after mutations.
- Show actionable error messages and preserve user input when a non-destructive request fails.
- Use optimistic updates only where safe and revert on server failure.
- Support refresh/navigation without losing important server-persisted state.
- Provide a clear logout path and session-expiration handling.

---

## 15. Testing and quality gates

Write and run tests. Do not rely on visual inspection alone.

### Backend tests

At minimum cover:

- Registration, sign-in, invalid credentials, and session expiration.
- RBAC for every role.
- Cross-customer, cross-restaurant, and cross-courier data isolation.
- Restaurant application submission, approval, rejection, and suspension.
- Menu/category/modifier CRUD and ownership checks.
- Basket validation and one-restaurant-per-order rule.
- Server-side total calculation and price snapshot immutability.
- Pricing calculation, exact rounding, minimum fare, maximum distance, vehicle adjustment, and fee beneficiary.
- Order creation and every permitted/forbidden state transition.
- Cancellation eligibility and mandatory reason handling.
- Concurrent courier assignment and duplicate assignment prevention.
- Courier availability/verification constraints.
- Review eligibility and duplicate review prevention.
- Support-case permissions.
- Audit-log creation for admin interventions.
- Payment exclusion invariant: no code path can mark a demo order as paid or execute a payment.

### Frontend tests

At minimum cover important components and form validation for:

- Customer browse, add to basket, checkout, order detail, and order history.
- Partner incoming order, accept/reject, preparation, ready-for-pickup, and menu edit.
- Courier offer acceptance, pickup, delivery, and issue reporting.
- Admin restaurant approval, courier management, dispatch, and tariff changes.
- Loading, empty, error, and permission-denied states.

### End-to-end tests

Use Playwright or an equivalent browser test runner for at least one complete end-to-end scenario:

1. Customer signs in.
2. Customer selects a restaurant and adds menu items.
3. Customer creates a demo order and sees the explicit payment-disabled notice.
4. Restaurant receives and accepts the order.
5. Restaurant marks it preparing and ready for pickup.
6. Admin or dispatch engine assigns an eligible courier.
7. Courier accepts the delivery, picks it up, and marks it delivered.
8. Customer sees the completed order and submits a review.
9. Admin sees the updated order metrics and audit trail.

Also test a rejection/cancellation or no-courier path.

### Build and static checks

Run all available:

- Backend unit/integration tests.
- Frontend unit/component tests.
- TypeScript type check.
- ESLint or equivalent lint.
- Python lint/format/type checks where configured.
- Production build of every app.
- Docker Compose config validation.
- Database migration upgrade from an empty database.
- Seed command twice to verify idempotency.

Fix failures that are caused by the implementation. Do not hide failures by weakening tests or disabling checks.

---

## 16. Local development and deployment experience

A developer must be able to clone the repository, configure environment variables, start the services, and use the demo without guessing.

Provide:

- Complete `README.md` with prerequisites, install commands, environment setup, migration, seed, run, test, and troubleshooting.
- `.env.example` with every required variable and safe placeholder values.
- Docker Compose for backend dependencies and a documented way to run all apps.
- A `Makefile` or cross-platform scripts with clear commands such as `make setup`, `make dev`, `make migrate`, `make seed`, `make test`, and `make build` where supported.
- One simple documented startup path. Do not require undocumented manual terminal steps.
- Health endpoint such as `/health` and readiness endpoint such as `/ready`.
- Structured logs and useful startup diagnostics.
- Database migrations; do not rely on automatic table creation as the only schema-management strategy.
- Backup/restore guidance for the database.
- Production deployment notes, TLS/reverse proxy setup, secret management, and backup expectations.

If a command cannot run in the current environment, document the exact blocker and provide a tested alternative when possible. Do not silently skip it.

---

## 17. Documentation that must ship with the implementation

Create and maintain these documents based on the actual implemented code, not aspirational prose:

- `README.md` — exact setup and demo usage.
- `docs/ARCHITECTURE.md` — app boundaries, backend modules, data flow, technology decisions.
- `docs/API.md` — main API groups, auth, examples, error contract.
- `docs/DATABASE.md` — entities, relationships, indexes, constraints, migrations.
- `docs/ORDER_LIFECYCLE.md` — state diagram, permitted actors/transitions, cancellation rules.
- `docs/PRICING.md` — formulas, fee ownership assumption, route-distance policy, rounding, snapshots.
- `docs/SECURITY.md` — authentication, authorization, data protection, threat considerations.
- `docs/ASSUMPTIONS.md` — every unresolved business decision and the default used in the demo.
- `docs/OPERATIONS.md` — startup, health checks, logs, backups, restore, deployment.

Do not claim features in documentation that are not implemented. If behavior changes during development, update the documentation accordingly.

---

## 18. Required screens and route inventory

The following is the minimum route/screen inventory. You may improve the names and information architecture, but no major user workflow may be omitted.

### Customer App

- `/` — home/discovery.
- `/search` — restaurant and menu search.
- `/restaurants/:id` — restaurant detail/menu.
- `/basket` — basket.
- `/checkout` — delivery address, price breakdown, demo payment-disabled notice, place order.
- `/orders` — order history and active orders.
- `/orders/:id` — order tracking/timeline.
- `/favorites` — saved restaurants/items if implemented in the data model.
- `/profile` — profile, addresses, preferences.
- `/support` — customer support.
- `/auth/sign-in`, `/auth/sign-up` — authentication.

### Restaurant Partner App

- `/` — partner overview.
- `/onboarding` — application/profile setup.
- `/orders` — order queue.
- `/orders/:id` — order detail and workflow controls.
- `/menu` — menu management.
- `/menu/categories` — category management.
- `/menu/items/:id` — item editor.
- `/storefront` — profile, images, hours, status.
- `/analytics` — operational and sales estimates.
- `/settings` — staff/profile/preferences.
- `/auth/sign-in`, `/auth/sign-up` — authentication.

### Courier App

- `/` — availability and active job overview.
- `/offers` — available delivery offers.
- `/deliveries/:id` — active delivery workflow/map.
- `/history` — delivery history.
- `/earnings` — demo earnings estimates.
- `/profile` — transport, verification, personal settings.
- `/auth/sign-in`, `/auth/sign-up` — authentication.

### Admin Panel

- `/` — operational overview.
- `/orders` and `/orders/:id` — order operations.
- `/restaurants` and `/restaurants/:id` — restaurant management.
- `/applications` — onboarding review.
- `/couriers` and `/couriers/:id` — courier management.
- `/customers` and `/customers/:id` — customer support context.
- `/catalog` — category/content management.
- `/dispatch` — assignment and exceptions.
- `/pricing` — pricing controls.
- `/service-areas` — zones and coverage.
- `/support` and `/support/:id` — issue handling.
- `/analytics` — reports.
- `/audit` — audit log.
- `/settings` — platform settings and admin permissions.
- `/auth/sign-in` — admin authentication.

All protected routes must enforce access rules on the server as well as in the UI.

---

## 19. UX details and realistic operational behavior

- Use realistic sample restaurant names and menu content, but identify seeded data as fictional demo data.
- Design the order status timeline so users understand what is happening and who must act next.
- Distinguish `restaurant accepted`, `preparing`, `ready`, `courier assigned`, `picked up`, `on the way`, and `delivered`; do not collapse all of them into a generic “processing” state.
- Display unavailable restaurants/items honestly and prevent checkout when the basket becomes invalid.
- If a restaurant rejects an order, explain the reason and update the customer order view. Since payment is disabled, do not invent a refund.
- If no courier can be assigned, keep the order visible in operations with an actionable exception state.
- Show courier/customer/restaurant contact details only to authorized parties and only when operationally necessary.
- Persist all important status and configuration changes.
- Every consequential admin edit must be auditable.
- Use empty states with relevant actions, not blank screens.
- Use consistent date/time and UZS formatting.
- Ensure a new user can understand each app without developer knowledge.

---

## 20. Performance, reliability, and maintainability

- Paginate large lists.
- Index common filters and foreign keys.
- Avoid repeated full-database scans for dashboards.
- Avoid unbounded location history; apply retention/aggregation strategy suitable for a demo and document production policy.
- Use database transactions for order creation, price snapshot creation, state transitions, and courier assignment.
- Add request IDs/correlation IDs to logs.
- Make important write operations idempotent where retries are plausible.
- Use sensible timeouts and handle backend unavailability gracefully.
- Ensure one failing external provider (maps, media storage, push) does not crash core order management.
- Do not add Redis, Celery, PostGIS, or other infrastructure merely for appearance. If an optional dependency is unavailable, implement a clean fallback and document it.
- Use typed boundaries and modular services; avoid giant route files, giant components, circular imports, or duplicated business logic.

---

## 21. Accessibility and responsive verification

At minimum inspect and test layouts around these viewport widths:

- 360 px phone.
- 390 px phone.
- 768 px tablet.
- 1024 px laptop/tablet landscape.
- 1440 px desktop.

Check keyboard navigation, visible focus, field labels, dialog focus behavior, contrast, touch targets, and reduced-motion behavior. Critical tasks must remain possible without hover.

---

## 22. Execution protocol — one continuous delivery, not phased handoff

You may internally organize your work in any order, but the user must receive one complete integrated result. Do not stop after a planning phase or ask the user to say “continue”.

Follow this execution protocol autonomously:

1. Inspect repository, current files, Git status, and available tooling.
2. Record any existing constraints and select the least disruptive viable architecture.
3. Implement the complete database schema and migrations.
4. Implement the complete backend domain, authorization, APIs, pricing, order lifecycle, dispatch, support, notifications, and audit.
5. Implement all three user-facing apps and the admin panel with complete navigation and workflows.
6. Connect every app to the shared backend and remove disconnected mock-only behavior.
7. Add deterministic demo data and seeded accounts.
8. Add local startup/deployment tooling and complete documentation.
9. Run migrations and seed from a clean database.
10. Run backend/frontend tests, type checks, lint, and production builds.
11. Run the complete end-to-end customer → restaurant → courier → customer review → admin scenario.
12. Fix defects and rerun the relevant checks.
13. Inspect the final Git diff and verify no secrets, generated junk, or accidental deletions are included.
14. Create the initial commit only after the integrated result is complete and checks have been run. Use a clear message such as `feat: build complete ZaaminEats demo platform`.
15. Report exactly what was implemented, commands used, checks that passed, checks that could not run, demo accounts, local URLs, known limitations, and the commit hash.

If the current Git repository already contains user changes, do not stage or commit unrelated work. Stage only the files belonging to this task. If a safe commit cannot be made because the repository has no Git metadata or the user's changes make the scope ambiguous, leave files intact and explain the exact reason; do not fabricate a commit hash.

---

## 23. Final acceptance checklist

Do not mark the work complete until each applicable item is true.

### Product completeness

- [ ] Customer App exists, runs, and uses the backend.
- [ ] Restaurant Partner App exists, runs, and uses the backend.
- [ ] Courier App exists, runs, and uses the backend.
- [ ] Admin Panel exists, runs, and uses the backend.
- [ ] All four surfaces have distinct navigation, role boundaries, and responsive layouts.
- [ ] All required workflows are functional, not decorative.

### Backend and data

- [ ] One shared backend and canonical database.
- [ ] Migrations work from a clean database.
- [ ] Seed command is deterministic and idempotent.
- [ ] Authentication and server-side RBAC work.
- [ ] Cross-tenant/customer/courier access is blocked.
- [ ] Catalog, basket, order, dispatch, courier, pricing, reviews, support, notifications, and audit data persist.
- [ ] Order lifecycle is enforced server-side.
- [ ] Order price snapshots are immutable.
- [ ] Pricing uses exact arithmetic and tests cover rounding.

### Payment exclusion

- [ ] No payment provider integration exists.
- [ ] No card collection/storage exists.
- [ ] No fake charge, refund, payout, or paid-success flow exists.
- [ ] Customer clearly sees that payment is disabled and no money is collected.
- [ ] Demo order payment state cannot become `PAID`.

### Design and usability

- [ ] Brand tokens are consistent.
- [ ] Uzbek Latin copy is usable throughout the demo.
- [ ] Phone, tablet, and desktop layouts have been checked.
- [ ] Loading, empty, error, and permission states are implemented.
- [ ] No dead buttons, broken images, fake links, or placeholder screens remain in required workflows.

### Quality and delivery

- [ ] Backend tests pass.
- [ ] Frontend type checks/tests pass.
- [ ] All app production builds pass.
- [ ] End-to-end workflow passes or the exact environment blocker is documented.
- [ ] README and required docs match actual implementation.
- [ ] `.env.example` contains no secrets.
- [ ] Git diff is reviewed and unrelated user work is preserved.
- [ ] Initial commit is created when safe and the real commit hash is reported.

---

## 24. Final response format

When the implementation is finished, provide a concise but specific delivery report containing:

1. **Completion status:** state plainly whether the entire requested scope is complete. Never call a partial result complete.
2. **Applications:** list the local URL/command for Customer, Restaurant, Courier, Admin, and API.
3. **Demo accounts:** list seeded role credentials and clearly mark them development-only.
4. **Verification:** list exact commands run and their real pass/fail results.
5. **Git:** provide the actual initial commit hash and message, or state why no commit was created.
6. **Limitations:** disclose unconfigured providers, unavailable environment features, and known demo-only behavior.

Do not conclude with “the foundation is ready”, “Phase 1 is complete”, “the rest can be added later”, or “tell me to continue”. The required deliverable is the complete integrated ZaaminEats demo platform described above.

---

# FINAL DIRECTIVE

**Build ZaaminEats as a complete, cohesive, working demo product now.** Deliver the Customer App, Restaurant Partner App, Courier App, Admin Panel, shared backend, database, order lifecycle, dispatch, pricing, role-based security, maps/location abstraction, notifications, support, analytics, demo data, documentation, tests, and runnable deployment setup together.

**Do not stop at a plan, scaffold, foundation, MVP, or first phase. Do not ask the user to request the next part. Do not omit an application. Do not fake functionality. Do not implement payments. Finish the entire non-payment product and verify it before reporting completion.**
