# 🚀 Glitch.com Free Hosting Guide - Cold Email Agent

## Overview
Glitch.com is 100% FREE hosting with NO CREDIT CARD required! Perfect for your Cold Email Agent.

---

## ✅ Why Glitch?

| Feature | Status |
|---------|--------|
| Free Forever | ✅ Yes |
| No Credit Card | ✅ Yes |
| WebSocket Support | ✅ Yes |
| Python Support | ✅ Yes |
| Auto HTTPS | ✅ Yes |
| GitHub Import | ✅ Yes |

---

## Step 1: Create Glitch Account

1. Go to [glitch.com](https://glitch.com)
2. Click **"Sign Up"** (top right)
3. Sign up with:
   - GitHub account (recommended), OR
   - Email (no card needed!)
4. Verify your email if required

---

## Step 2: Create New Project

1. Click **"New Project"** button
2. Select **"glitch-hello-website"** or **"Import from GitHub"**

---

## Step 3: Import Your Repository

### Method A: Import from GitHub (Recommended)

1. In Glitch editor, click on project name
2. Select **"Advanced Options"**
3. Click **"Import from GitHub"**
4. Enter your repo URL:
   ```
   https://github.com/mutahiershahzad-create/cold-email
   ```
5. Click **"Import"**

### Method B: Manual Upload

1. Create new project
2. Delete default files
3. Drag and drop all your project files
4. Or paste code directly in editor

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

## Step 5: Configure Project

1. Make sure `glitch.json` and `start.sh` files exist
2. Glitch will automatically run `start.sh`
3. The app will install dependencies and start

---

## Step 6: Get Your Live URL

Your app will be live at:
```
https://your-project-name.glitch.me
```

To change project name:
1. Click project name at top
2. Select **"Settings"**
3. Change **"Project Name"**
4. Your new URL will be: `https://new-name.glitch.me`

---

## Step 7: Test Your App

1. Open your Glitch URL in browser
2. Dashboard should load
3. Test WebSocket connection
4. Check logs in Glitch editor (click **"Logs"** button)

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