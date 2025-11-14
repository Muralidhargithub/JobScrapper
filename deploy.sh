#!/bin/bash

echo "🚀 DEPLOYING TO RAILWAY (FREE)"
echo "==============================="
echo ""

# Check if railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo "📦 Railway CLI not found. Installing..."
    echo ""
    echo "Choose installation method:"
    echo "  1. Homebrew (Mac): brew install railway"
    echo "  2. NPM: npm install -g @railway/cli"
    echo "  3. Or use Railway website (no CLI needed)"
    echo ""
    echo "Visit: https://railway.app"
    exit 1
fi

echo "✅ Railway CLI found!"
echo ""

# Login
echo "🔐 Logging in to Railway..."
railway login

echo ""
echo "📋 Creating/selecting project..."
railway init

echo ""
echo "🚀 Deploying your app..."
railway up

echo ""
echo "✅ DEPLOYMENT COMPLETE!"
echo "==============================="
echo ""
echo "🌐 Your app is now live!"
echo ""
echo "📊 View your app:"
railway open

echo ""
echo "🔗 Share these URLs with students:"
echo ""
echo "   Registration: https://your-app.railway.app/register"
echo "   API Docs: https://your-app.railway.app/docs"
echo "   Stats: https://your-app.railway.app/stats"
echo ""
echo "💡 To see your actual URL, run: railway open"
echo ""
echo "📝 To view logs: railway logs"
echo "🔄 To update: railway up"
echo ""
echo "🎉 SUCCESS! Your job matching platform is live! 🎉"

