
set -e

echo ""
echo "🚀  Setting up getUpdated (fixed build)…"
echo ""

# 1. Virtual environment
python3 -m venv venv
# shellcheck disable=SC1091
source venv/bin/activate

# 2. Dependencies
echo "📦  Installing Python packages…"
pip install -r requirements.txt -q

# 3. Migrations
echo "🗄️   Running migrations…"
python manage.py migrate

# 4. Seed categories + sample articles
echo "🌱  Seeding categories and sample articles…"
python manage.py seed_data

# 5. Static files
echo "📁  Collecting static files…"   #it collects js,css images into one folder for production
python manage.py collectstatic --noinput -v 0

echo ""
echo "═══════════════════════════════════════════"
echo "✅  Setup complete!"
echo ""
echo "  Next:"
echo "  1.  python manage.py createsuperuser"
echo "  2.  python manage.py runserver"
echo "  3.  Open → http://127.0.0.1:8000"
echo ""
echo "  Admin panel → http://127.0.0.1:8000/admin"
echo ""
echo "  Optional live news:"
echo "  export NEWS_API_KEY=your_key   # from newsapi.org"
echo "  (free tier: 100 requests/day)"
echo "═══════════════════════════════════════════"
echo ""

