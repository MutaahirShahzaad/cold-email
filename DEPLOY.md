# 🚀 Free Hosting Deployment Guide - Cold Email Agent

## Overview
This guide will help you deploy your Cold Email Agent on **Render.com** for FREE.

## Prerequisites
- GitHub account (you already have this)
- Render account (free to create)
- Your API keys ready

---

## Step 1: Push Code to GitHub

Your code is already on GitHub at:
```
https://github.com/mutahiershahzad-create/cold-email
```

Make sure to push the new files (Dockerfile, render.yaml, .dockerignore):

```bash
git add .
git commit -m "feat: add deployment configuration for Render"
git push origin main
```

---

## Step 2: Create Render Account

1. Go to [render.com](https://render.com)
2. Click **"Get Started"** (top right)
3. Sign up using your **GitHub account** (recommended)
4. Authorize Render to access your repositories

---

## Step 3: Deploy Using Blueprint (Easiest Method)

### Option A: Using render.yaml (Blueprint)

1. In Render dashboard, click **"New"** → **" Blueprint"**
2. Connect your GitHub repository: `mutahiershahzad-create/cold-email`
3. Render will detect `render.yaml` automatically
4. Review the configuration
5. Click **"Apply"**

### Option B: Manual Setup

1. In Render dashboard, click **"New"** → **"Web Service"**
2. Connect repository: `mutahiershahzad-create/cold-email`
3. Configure:
   - **Name**: `cold-email-agent`
   - **Region**: Oregon (US West) or Frankfurt (EU)
   - **Runtime**: Docker
   - **Plan**: Free
   - **Dockerfile Path**: `./Dockerfile`

---

## Step 4: Add Environment Variables

In your service dashboard, go to **Environment** tab and add:

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Your Groq API key | ✅ Yes |
| `TAVILY_API_KEY` | Your Tavily API key | ✅ Yes |

### For Google Sheets (if needed):
You'll also need to add your Google credentials JSON as a variable.

---

## Step 5: Deploy!

1. Click **"Create Web Service"** or **"Apply"**
2. Wait 5-10 minutes for first build
3. Render will show build logs in real-time
4. Once deployed, you'll get a URL like:
   ```
   https://cold-email-agent.onrender.com
   ```

---

## Free Tier Limits

| Feature | Limit |
|---------|-------|
| Hours/month | 750 hours |
| Sleep after inactivity | 15 minutes |
| Cold start time | ~30 seconds |
| RAM | 512 MB |
| CPU | 0.1 vCPU |

---

## Important Notes

### ⚠️ Free Tier Sleeps After 15 Minutes
The service "spins down" after 15 minutes of inactivity. First request after sleep takes ~30 seconds.

### ✅ Solutions for Sleep Issue:
1. **Accept it** - 30-second wait is fine for most use cases
2. **Use external ping service** - Services like UptimeRobot can ping every 10 minutes
3. **Upgrade to Starter plan** - $7/month for always-on

---

## Setting Up UptimeRobot (Free Ping Service)

1. Go to [uptimerobot.com](https://uptimerobot.com)
2. Create free account
3. Add new monitor:
   - Type: HTTP(s)
   - URL: `https://your-app.onrender.com`
   - Interval: 5 minutes
4. This keeps your app awake!

---

## Troubleshooting

### Build Fails
- Check build logs in Render dashboard
- Ensure all dependencies in `requirements.txt` are correct
- Check Python version compatibility

### App Crashes
- Check logs in Render dashboard
- Verify all environment variables are set
- Check for missing credentials files

### WebSocket Not Working
- Render supports WebSockets on free tier
- Make sure your app uses `ws://` not `wss://` internally
- External access should use `wss://` (secure WebSocket)

---

## Your App URLs After Deployment

| Endpoint | URL |
|----------|-----|
| Dashboard | `https://your-app.onrender.com/` |
| WebSocket | `wss://your-app.onrender.com/ws` |
| MCP Status | `https://your-app.onrender.com/api/mcp-status` |

---

## Quick Commands

```bash
# Push new code to trigger redeploy
git add . && git commit -m "update" && git push

# View local logs (if testing)
docker build -t cold-email .
docker run -p 8000:8000 cold-email
```

---

## Summary

1. ✅ Push code to GitHub
2. ✅ Create Render account
3. ✅ Deploy with Blueprint or Manual
4. ✅ Add environment variables
5. ✅ Wait for build (~5-10 min)
6. ✅ Access your live app!

**Total Cost: $0/month** 🎉