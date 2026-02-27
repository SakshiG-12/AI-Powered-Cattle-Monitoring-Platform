#!/usr/bin/env node

const { spawn } = require('child_process');
const path = require('path');

console.log('🚀 Starting Cattle Monitoring Platform Frontend...');

// Start the React development server
const child = spawn('npm', ['start'], {
  cwd: path.join(__dirname),
  stdio: 'inherit',
  shell: true
});

child.on('error', (error) => {
  console.error('❌ Failed to start frontend:', error);
  process.exit(1);
});

child.on('close', (code) => {
  console.log(`👋 Frontend server exited with code ${code}`);
  process.exit(code);
});

// Handle process termination
process.on('SIGINT', () => {
  console.log('\n🛑 Shutting down frontend server...');
  child.kill('SIGINT');
});

process.on('SIGTERM', () => {
  console.log('\n🛑 Shutting down frontend server...');
  child.kill('SIGTERM');
});
