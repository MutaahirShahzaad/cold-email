// server.js - Glitch Node.js wrapper for Python FastAPI app
// This file runs Python uvicorn server as a child process

const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const { spawn } = require('child_process');
const path = require('path');
require('dotenv').config({ path: path.resolve(__dirname, '..', 'backend', '.env') });

const app = express();
const PORT = process.env.PORT || 3000;
const PYTHON_PORT = 8000;
const backendDir = path.resolve(__dirname, '..', 'backend');

// Start Python uvicorn server
console.log('Starting Python FastAPI server...');

const pythonProcess = spawn('python', [
  '-m', 'uvicorn',
  'app:app',
  '--host', '0.0.0.0',
  '--port', PYTHON_PORT.toString()
], {
  cwd: backendDir,
  env: process.env,
  stdio: 'inherit'
});

pythonProcess.on('error', (err) => {
  console.error('Failed to start Python server:', err);
});

pythonProcess.on('exit', (code) => {
  console.log(`Python server exited with code ${code}`);
});

// Wait for Python server to start, then proxy requests
setTimeout(() => {
  console.log('Setting up proxy to Python server...');
}, 5000);

// Proxy all requests to Python FastAPI server
app.use('/', createProxyMiddleware({
  target: `http://localhost:${PYTHON_PORT}`,
  changeOrigin: true,
  ws: true, // Enable WebSocket proxy
  logLevel: 'info'
}));

app.listen(PORT, () => {
  console.log(`Node.js proxy server running on port ${PORT}`);
  console.log(`Proxying to Python server on port ${PYTHON_PORT}`);
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('Shutting down...');
  pythonProcess.kill();
  process.exit(0);
});
