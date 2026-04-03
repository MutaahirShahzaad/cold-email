# La Ribera — Vercel Deployment Guide

> Step-by-step checklist for deploying to production on Vercel.
> Region: `mad1` (Madrid) · Runtime: Node.js · DB: PostgreSQL (Neon or Supabase)

---

## Prerequisites Checklist

- [ ] GitHub repo pushed and up-to-date (`git push origin main`)
- [ ] Vercel account at [vercel.com](https://vercel.com)
- [ ] PostgreSQL provider account (Neon **or** Supabase — see Step 1)

---

## Step 1 — Provision a PostgreSQL Database

> Vercel Postgres is discontinued. Use **Neon** (recommended) or **Supabase**.

### Option A — Neon (recommended)

1. Sign up at [neon.tech](https://neon.tech)
2. Create a new project → name it `laribera`
3. Choose region: **EU West** (closest to Madrid)
4. After creation, go to **Connection Details** and copy:
   - **Pooled connection string** → this is your `DATABASE_URL`
   - **Direct connection string** → this is your `DIRECT_URL`

   They look like:
   ```
   DATABASE_URL=postgresql://user:pass@ep-xxx-pooler.c-3.us-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require
   DIRECT_URL=postgresql://user:pass@ep-xxx.c-3.us-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require
   ```
   > The pooled URL has `-pooler` in the hostname. Prisma uses `DIRECT_URL` for migrations and `DATABASE_URL` (pooled) for runtime queries via the driver adapter.

### Option B — Supabase

1. Sign up at [supabase.com](https://supabase.com)
2. Create a new project → name it `laribera`, region: **West EU (Ireland)**
3. Go to **Settings → Database → Connection string**:
   - **URI (pooler, Transaction mode, port 6543)** → `DATABASE_URL`
   - **URI (direct, port 5432)** → `DIRECT_URL`

---

## Step 2 — Run Database Migrations Locally

Before deploying, run migrations against the production DB from your machine:

```bash
# Set environment variables temporarily
set DIRECT_URL=postgresql://...your-direct-url...

# Run migrations (uses DIRECT_URL via prisma.config.ts)
npm run db:migrate:prod

# Seed initial data (mall, floors, categories, shops)
set DATABASE_URL=postgresql://...your-pooled-url...
npm run db:seed
```

> **Windows PowerShell alternative:**
> ```powershell
> $env:DIRECT_URL="postgresql://..."
> $env:DATABASE_URL="postgresql://..."
> npm run db:migrate:prod
> npm run db:seed
> ```

---

## Step 3 — Set Up Vercel Project

### Via Vercel Dashboard (recommended for first-time setup)

1. Go to [vercel.com/new](https://vercel.com/new)
2. Click **"Import Git Repository"** → connect your GitHub account
3. Select the `IshtiaaqAli/website` repository
4. Framework Preset: **Next.js** (auto-detected via `vercel.json`)
5. Build settings are pre-configured in `vercel.json`:
   - Build Command: `npm run build` (runs `prisma generate && next build`)
   - Install Command: `npm install` (runs `postinstall: prisma generate`)
6. **Do NOT deploy yet** — add environment variables first (Step 4)

### Via Vercel CLI

```bash
npm i -g vercel
vercel login
vercel link    # links this directory to the Vercel project
```

---

## Step 4 — Configure Environment Variables in Vercel

Go to **Vercel Dashboard → Your Project → Settings → Environment Variables**

Add the following for **Production** (and optionally Preview):

| Variable | Value | Notes |
|----------|-------|-------|
| `DATABASE_URL` | `postgresql://...-pooler...?sslmode=require&channel_binding=require` | Pooled connection — hostname has `-pooler` |
| `DIRECT_URL` | `postgresql://...?sslmode=require&channel_binding=require` | Direct connection — same URL without `-pooler` in hostname |
| `ADMIN_EMAIL` | `admin@laribera.es` | Admin panel login email |
| `ADMIN_PASSWORD` | `(strong password)` | Min 12 chars, store securely |
| `NEXT_PUBLIC_SITE_NAME` | `La Ribera` | Displayed in UI |
| `NEXT_PUBLIC_SITE_URL` | `https://mall-site.vercel.app` | Your production URL |
| `BLOB_READ_WRITE_TOKEN` | *(see Step 5)* | Only needed for image uploads |

> **Security**: Never prefix secrets with `NEXT_PUBLIC_` — only `NEXT_PUBLIC_SITE_NAME` and `NEXT_PUBLIC_SITE_URL` are safe to expose to the browser.

### Via Vercel CLI (alternative)

```bash
vercel env add DATABASE_URL production
vercel env add DIRECT_URL production
vercel env add ADMIN_EMAIL production
vercel env add ADMIN_PASSWORD production
vercel env add NEXT_PUBLIC_SITE_NAME production
vercel env add NEXT_PUBLIC_SITE_URL production
```

---

## Step 5 — Set Up Vercel Blob (Optional — for image uploads)

Only needed if you want the admin panel to support image uploads.

1. Go to **Vercel Dashboard → Storage → Create Store → Blob**
2. Name it `laribera-media`, connect to your project
3. Vercel will auto-add `BLOB_READ_WRITE_TOKEN` to your environment variables

---

## Step 6 — Deploy

### First Deployment

```bash
vercel --prod
```

Or click **"Deploy"** in the Vercel Dashboard after adding env vars.

### What happens during the build:

```
npm install
  └─ postinstall: prisma generate   ← generates Prisma client

npm run build
  └─ prisma generate                 ← regenerates (safe idempotent)
  └─ next build                      ← compiles the Next.js app
```

---

## Step 7 — Verify Deployment

After deploy succeeds:

- [ ] Visit `https://your-domain.vercel.app` — homepage loads
- [ ] Visit `/map` — interactive mall map renders (with fallback if DB not seeded)
- [ ] Visit `/shops` — shop listing loads
- [ ] Visit `/admin` — admin login form appears
- [ ] Test admin login with `ADMIN_EMAIL` / `ADMIN_PASSWORD`
- [ ] Check Vercel Function logs for any DB connection errors

---

## Step 8 — Custom Domain (Optional)

1. **Vercel Dashboard → Your Project → Settings → Domains**
2. Add your domain (e.g., `laribera.es` or `www.laribera.es`)
3. Update your DNS records as instructed by Vercel
4. Update `NEXT_PUBLIC_SITE_URL` env var to the new domain
5. Redeploy: `vercel --prod`

---

## Ongoing Deployments

Every `git push` to `main` triggers an automatic deployment on Vercel.

```bash
# Local development workflow
git add .
git commit -m "feat: ..."
git push origin main    # → Vercel auto-deploys
```

For database schema changes:
```bash
# 1. Create migration locally
npm run db:migrate

# 2. Run migration against production
set DIRECT_URL=postgresql://...
npm run db:migrate:prod

# 3. Deploy updated code
git push origin main
```

---

## Troubleshooting

### Build fails: `Cannot find module '.prisma/client/default'`
- Ensure `postinstall: "prisma generate"` is in `package.json` ✓ (already set)
- Ensure `build: "prisma generate && next build"` ✓ (already set)

### Runtime error: `DATABASE_URL is not set`
- Check Vercel env vars are set for **Production** environment
- Re-deploy after adding env vars

### DB connection timeout
- For Neon: ensure `?sslmode=require` is in the connection string
- For Supabase: use port `6543` (pooler) for `DATABASE_URL`, port `5432` for `DIRECT_URL`
- Check Vercel Function region matches DB region (both `mad1`/EU West)

### Map page shows fallback (no shops)
- The map page has a graceful fallback — this is expected if the DB is empty
- Run `npm run db:seed` against the production DB to populate shops

### Admin routes not protected (redirect to login not working)
- The request interception layer lives in `proxy.ts` (Next.js 16 convention; `middleware.ts` is deprecated)
- It exports `export function proxy(...)` with the `/admin/:path*` matcher
- If admin protection breaks after a Next.js upgrade, verify the export name matches the new convention

---

## Environment Summary

```
Production URL:  https://mall-site.vercel.app (or custom domain)
Vercel Region:   mad1 (Madrid)
Node.js Runtime: Node.js 20.x (Vercel default)
DB Provider:     Neon or Supabase (PostgreSQL 15+)
Image Storage:   Vercel Blob (optional at launch)
Build Time:      ~60-90 seconds
Cold Start:      ~500ms (serverless, Fluid Compute)