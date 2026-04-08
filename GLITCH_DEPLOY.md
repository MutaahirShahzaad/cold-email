# 🚀 Glitch.com Free Hosting Guide - Cold Email Agent

## Overview
Glitch.com is 100% FREE hosting with NO CREDIT CARD required! This guide shows how to run Python FastAPI app on Glitch.

---

## ✅ Why Glitch?

| Feature | Status |
|---------|--------|
| Free Forever | ✅ Yes |
| No Credit Card | ✅ Yes |
| WebSocket Support | ✅ Yes |
| Python Support | ✅ Yes (via Node wrapper) |
| Auto HTTPS | ✅ Yes |
| GitHub Import | ✅ Yes |

---

## ⚠️ Important: Glitch Python Setup

Glitch is primarily for Node.js, but we use a **Node.js wrapper** to run Python apps:

```
Node.js (port 3000) → Proxies to → Python FastAPI (port 8000)
```

---

## Step 1: Create Glitch Account

1. Go to [glitch.com](https://glitch.com)
2. Click **"Sign Up"** (top right)
3. Sign up with **GitHub account** (recommended)
4. **No credit card required!** ✅

---

## Step 2: Import from GitHub

### Method A: Direct Import (Recommended)

1. Click **"New Project"**
2. Select **"Import from GitHub"**
3. Enter repo URL:
   ```
   https://github.com/mutahiershahzad-create/cold-email
   ```
4. Click **"OK"**

### Method B: Manual Setup

1. Create new **"glitch-hello-node"** project
2. Delete all default files
3. Upload your files or paste code
4. Make sure these files exist:
   - `package.json` ✅
   - `server.js` ✅
   - `requirements.txt` ✅
   - `app.py` ✅

---

## Step 3: Install Python Dependencies

Glitch automatically runs `npm install` for Node.js packages.

For Python packages, open **Terminal** in Glitch:

1. Click **"Tools"** → **"Terminal"**
2. Run:
   ```bash
   pip3 install -r requirements.txt
   ```

**Note:** You may need to do this each time project wakes from sleep.

---

## Step 4: Add Environment Variables

1. In Glitch editor, click **".env"** file in left sidebar
2. Add your secrets:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   TAVILY_API_KEY=your_tavily_api_key_here
   ```
3. **Important:** Never commit .env file to GitHub!

---

## Step 5: Start the App

The app starts automatically when you:
- Import the project
- Make changes to files
- Click **"Show"** → **"In a New Window"**

Glitch runs `npm start` which executes `server.js`, which:
1. Starts Python FastAPI server on port 8000
2. Starts Node.js proxy on port 3000
3. Proxies all requests to Python

---

## Step 6: Get Your Live URL

Your app is live at:
```
https://your-project-name.glitch.me
```

To change project name:
1. Click project name at top
2. Select **"Settings"**
3. Change **"Project Name"**

---

## Step 7: Verify Python is Running

1. Click **"Tools"** → **"Logs"**
2. You should see:
   ```
   Starting Python FastAPI server...
   Node.js proxy server running on port 3000
   ```

3. Open your URL: `https://your-project.glitch.me`
4. Dashboard should load!

---

## 📋 Quick Reference

### Your App URLs:
| Endpoint | URL |
|----------|-----|
| Dashboard | `https://your-project.glitch.me/` |
| WebSocket | `wss://your-project.glitch.me/ws` |
| MCP Status | `https://your-project.glitch.me/api/mcp-status` |

### Glitch Limits (Free):
| Feature | Limit |
|---------|-------|
| Sleep after | 5 min inactivity |
| Wake time | ~10 seconds |
| Storage | 128 MB |
| Memory | 512 MB |

---

## 🔧 Useful Glitch Tips

### Keep App Awake (Optional):
Use a free ping service like UptimeRobot:
1. Go to [uptimerobot.com](https://uptimerobot.com)
2. Create free account
3. Add monitor with your Glitch URL
4. Set interval to 4 minutes
5. App won't sleep!

### View Logs:
- Click **"Logs"** button in Glitch editor
- See all console output in real-time

### Restart App:
- In Glitch editor, click **"Tools"** → **"Terminal"**
- Type: `refresh`

### Download Project:
- Click **"Tools"** → **"Download Project"**

---

## 🐛 Troubleshooting

### App Won't Start:
1. Check `start.sh` has correct permissions
2. Check logs for errors
3. Verify all dependencies in `requirements.txt`

### WebSocket Not Working:
- Use `wss://` (secure) not `ws://`
- Glitch auto-provides HTTPS

### Environment Variables Missing:
1. Check `.env` file exists
2. Format: `KEY=value` (no quotes needed)
3. Restart app after adding variables

---

## 🎉 Summary

1. ✅ Create Glitch account (no card needed)
2. ✅ Import from GitHub
3. ✅ Add environment variables in `.env`
4. ✅ App starts automatically
5. ✅ Live at `https://your-project.glitch.me`

**Total Cost: $0 FOREVER!** 🎉

---

## Need Help?

- Glitch Help: [glitch.com/help](https://glitch.com/help)
- Glitch Discord: [discord.gg/glitch](https://discord.gg/glitch)