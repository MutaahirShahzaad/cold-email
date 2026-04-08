# 🚀 Koyeb Free Hosting Guide - Cold Email Agent

## Overview
Koyeb provides **$5.50 FREE credit/month** with **NO CREDIT CARD required**! Perfect for Python apps.

---

## ✅ Why Koyeb?

| Feature | Status |
|---------|--------|
| Free Credit | $5.50/month |
| No Credit Card | ✅ Yes |
| WebSocket Support | ✅ Yes |
| Python Support | ✅ Yes |
| Docker Support | ✅ Yes |
| Auto HTTPS | ✅ Yes |
| GitHub Deploy | ✅ Yes |

---

## Step 1: Create Koyeb Account

1. Go to [koyeb.com](https://www.koyeb.com)
2. Click **"Sign Up"** 
3. Sign up with **GitHub** account (recommended)
4. **No credit card required!** ✅

---

## Step 2: Create New App

1. In Koyeb dashboard, click **"Create App"**
2. Choose **"GitHub"** as deployment method
3. Select your repository: `mutahiershahzad-create/cold-email`
4. Select branch: `main`

---

## Step 3: Configure Service

1. **Name**: `cold-email-agent`
2. **Region**: Washington DC or Frankfurt (closest to your users)
3. **Instance Type**: Free (Nano)
4. **Builder**: 
   - Select **"Dockerfile"**
   - Dockerfile path: `./Dockerfile`
5. **Port**: `8000`

---

## Step 4: Add Environment Variables

Click **"Add Variable"** and add:

| Variable | Value |
|----------|-------|
| `GROQ_API_KEY` | Your Groq API key |
| `TAVILY_API_KEY` | Your Tavily API key |

---

## Step 5: Deploy!

1. Click **"Deploy"** button
2. Wait 3-5 minutes for deployment
3. Your app will be live at:
   ```
   https://cold-email-agent-<your-namespace>.koyeb.app
   ```

---

## 📋 Quick Reference

### Your App URLs:
| Endpoint | URL |
|----------|-----|
| Dashboard | `https://your-app.koyeb.app/` |
| WebSocket | `wss://your-app.koyeb.app/ws` |
| MCP Status | `https://your-app.koyeb.app/api/mcp-status` |

### Koyeb Free Tier:
| Feature | Limit |
|---------|-------|
| Credit | $5.50/month FREE |
| Instance | Nano (0.1 vCPU, 512MB RAM) |
| Bandwidth | 100GB/month |
| Apps | 3 apps |

---

## 🔧 Alternative: Deploy with Docker Image

If GitHub doesn't work, use Docker Hub:

1. Build and push to Docker Hub:
   ```bash
   docker build -t your-username/cold-email-agent .
   docker push your-username/cold-email-agent
   ```

2. In Koyeb, select **"Docker Hub"** as source
3. Enter your image: `your-username/cold-email-agent`

---

## 🐛 Troubleshooting

### App Won't Start:
1. Check logs in Koyeb dashboard
2. Verify Dockerfile is correct
3. Check environment variables

### Port Issues:
- Make sure app uses `$PORT` or `PORT` environment variable
- Our Dockerfile defaults to port 8000

### Memory Issues:
- Free tier has 512MB RAM
- If app crashes, check memory usage

---

## 🎉 Summary

1. ✅ Create Koyeb account (no card needed)
2. ✅ Connect GitHub repository
3. ✅ Select Dockerfile builder
4. ✅ Add environment variables
5. ✅ Deploy!
6. ✅ Live at `https://your-app.koyeb.app`

**Total Cost: $0/month** (Free $5.50 credit covers Nano instance!)

---

## Need Help?

- Koyeb Docs: [koyeb.com/docs](https://www.koyeb.com/docs)
- Koyeb Support: [support@koyeb.com](mailto:support@koyeb.com)