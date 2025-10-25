#!/bin/bash
# Setup for Production-like Testing
# This script configures URLs for testing email links

echo "======================================================================="
echo "  PRODUCTION-LIKE TESTING SETUP"
echo "======================================================================="

# Get the local network IP
NETWORK_IP=$(ip route get 1.2.3.4 | awk '{print $7}' | head -n 1)

echo ""
echo "📡 Detected Network IP: $NETWORK_IP"
echo ""
echo "Your frontend will be accessible at:"
echo "  http://$NETWORK_IP:3000"
echo ""
echo "This means email links will work from:"
echo "  ✅ This computer"
echo "  ✅ Other devices on same network (phones, tablets)"
echo "  ✅ Email clients on any device"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
fi

# Update or add FRONTEND_URL in .env
if grep -q "^FRONTEND_URL=" .env; then
    echo "📝 Updating FRONTEND_URL in .env..."
    sed -i "s|^FRONTEND_URL=.*|FRONTEND_URL=http://$NETWORK_IP:3000|" .env
else
    echo "📝 Adding FRONTEND_URL to .env..."
    echo "" >> .env
    echo "# Frontend URL for email links" >> .env
    echo "FRONTEND_URL=http://$NETWORK_IP:3000" >> .env
fi

echo "✅ Updated .env with:"
echo "   FRONTEND_URL=http://$NETWORK_IP:3000"
echo ""
echo "======================================================================="
echo "  NEXT STEPS"
echo "======================================================================="
echo ""
echo "1. Restart your services:"
echo "   ./start-all.sh"
echo ""
echo "2. Access frontend from any device:"
echo "   http://$NETWORK_IP:3000"
echo ""
echo "3. Test email links:"
echo "   - Register a new user"
echo "   - Request a package"
echo "   - Check emails and click the links"
echo "   - Links will work from email client!"
echo ""
echo "======================================================================="
echo ""
echo "⚠️  IMPORTANT NOTES:"
echo ""
echo "1. Your firewall must allow connections on port 3000"
echo "   Run: sudo firewall-cmd --add-port=3000/tcp --permanent"
echo "   Run: sudo firewall-cmd --reload"
echo ""
echo "2. Both frontend and backend must be accessible:"
echo "   Frontend: http://$NETWORK_IP:3000"
echo "   Backend:  http://$NETWORK_IP:8000"
echo ""
echo "3. For mobile testing, connect phone to same WiFi network"
echo ""
echo "======================================================================="
