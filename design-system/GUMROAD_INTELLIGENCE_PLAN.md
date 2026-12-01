# GUMROAD REVENUE INTELLIGENCE SYSTEM — ARCHITECTURE & IMPLEMENTATION PLAN

## 1. Available Gumroad API Endpoints
Based on the official Gumroad API v2 specifications and our backend integration (`sellable.js`, `gumroadPublisher.js`):
- `GET https://api.gumroad.com/v2/products` — List all products, prices, URLs, and states.
- `GET https://api.gumroad.com/v2/products/{product_id}` — Get single product details.
- `POST https://api.gumroad.com/v2/products` — Create a product.
- `PUT https://api.gumroad.com/v2/products/{product_id}` — Update a product.
- `GET https://api.gumroad.com/v2/sales` — List sales (supports pagination, filtering by product_id, email, before/after dates).
- `GET https://api.gumroad.com/v2/sales/{sale_id}` — Get single sale details.
- `GET https://api.gumroad.com/v2/subscribers` — List recurring subscribers.
- `GET https://api.gumroad.com/v2/subscribers/{subscriber_id}` — Get subscription status.
- `POST https://api.gumroad.com/v2/sales/{sale_id}/refund` — Issue a refund.

---

## 2. Reporting & Sales Metrics
- **Gross Revenue & Net Revenue** (after Gumroad fees)
- **Order Metrics:** Average Order Value (AOV), refund count & refund rate percentage
- **Customer Metrics:** Unique customer count, repeat customer rate (customers with >= 2 purchases)
- **Product & Category Breakdown:** Sales volume, gross revenue, and conversion ranking per product
- **Affiliate Performance:** Sales generated via affiliate links, affiliate commissions paid

---

## 3. Database Schema (`supabase/migrations/20261129_gumroad_revenue_intelligence.sql`)

```sql
CREATE TABLE IF NOT EXISTS gumroad_sales (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  sale_id TEXT UNIQUE NOT NULL,
  product_id TEXT NOT NULL,
  product_name TEXT NOT NULL,
  price NUMERIC(10,2) NOT NULL,
  currency TEXT DEFAULT 'USD',
  buyer_email TEXT,
  refunded BOOLEAN DEFAULT FALSE,
  affiliate TEXT,
  affiliate_commission NUMERIC(10,2) DEFAULT 0,
  created_at TIMESTAMPTZ NOT NULL,
  synced_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS gumroad_products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  product_id TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  description TEXT,
  price NUMERIC(10,2) NOT NULL,
  url TEXT,
  sales_count INTEGER DEFAULT 0,
  total_revenue NUMERIC(10,2) DEFAULT 0,
  updated_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_gumroad_sales_created_at ON gumroad_sales(created_at);
CREATE INDEX IF NOT EXISTS idx_gumroad_sales_product_id ON gumroad_sales(product_id);
```

---

## 4. Webhook Architecture (`api/gumroad-webhook.js` or Supabase Edge Function)
Gumroad sends `application/x-www-form-urlencoded` POST requests on sale events (`ping`, `sale`, `refund`, `subscription_updated`).
- **Endpoint:** `https://digitallydefined-os-backend.vercel.app/api/gumroad-webhook`
- **Handler Logic:**
  1. Parse form-encoded body (`product_id`, `sale_id`, `price`, `email`, `refunded`, etc.).
  2. Upsert record into `gumroad_sales`.
  3. Update aggregate product metrics in `gumroad_products`.
  4. Write revenue event to Notion `NOTION_MONEY_DB_ID` and trigger real-time Slack notification to `#hermes-briefs`.

---

## 5. KPI Calculations
- **Revenue Today:** `SELECT SUM(price) FROM gumroad_sales WHERE created_at >= CURRENT_DATE AND refunded = FALSE`
- **Revenue This Week:** `SELECT SUM(price) FROM gumroad_sales WHERE created_at >= date_trunc('week', NOW()) AND refunded = FALSE`
- **Revenue This Month:** `SELECT SUM(price) FROM gumroad_sales WHERE created_at >= date_trunc('month', NOW()) AND refunded = FALSE`
- **Revenue This Year:** `SELECT SUM(price) FROM gumroad_sales WHERE created_at >= date_trunc('year', NOW()) AND refunded = FALSE`
- **Average Order Value (AOV):** `SELECT AVG(price) FROM gumroad_sales WHERE refunded = FALSE`
- **Refund Rate:** `SELECT (COUNT(*) FILTER (WHERE refunded = TRUE)::numeric / COUNT(*)::numeric) * 100 FROM gumroad_sales`
- **Repeat Customer Rate:** `SELECT (COUNT(buyer_email) FILTER (WHERE purchase_count > 1)::numeric / COUNT(DISTINCT buyer_email)::numeric) * 100 FROM (SELECT buyer_email, COUNT(*) as purchase_count FROM gumroad_sales GROUP BY buyer_email) sub`
- **Product Performance Rankings:** `SELECT product_name, COUNT(*) as units_sold, SUM(price) as gross_revenue FROM gumroad_sales WHERE refunded = FALSE GROUP BY product_name ORDER BY gross_revenue DESC`

---

## 6. Implementation Plans

### A. API Integration
1. Store `GUMROAD_ACCESS_TOKEN` as a secure environment variable in Vercel and Supabase secrets.
2. Implement robust error handling with exponential backoff for Gumroad rate limits (max 60 req/min).

### B. Data Synchronization
1. Create a Supabase Edge Function (`sync-gumroad`) scheduled via `pg_cron` or Vercel cron every 30 minutes to fetch recent sales from `https://api.gumroad.com/v2/sales`.

### C. Revenue Dashboard Widgets (`RevenueTab.jsx`)
- Build React metric cards for Revenue Today/Week/Month, AOV, Refund Rate, and Repeat Customer Rate.
- Render a Product Performance Ranking bar chart.

### D. Forecasting Models & Opportunity Detection
- Use historical sales velocity to project end-of-month revenue.
- Flag products with declining conversion or high refund rates for automated review in Notion.
