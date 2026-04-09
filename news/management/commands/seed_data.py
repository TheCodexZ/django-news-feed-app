from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from news.models import Category, Article

CATEGORIES = [
    ('Technology',    'technology',    '💻'),
    ('Business',      'business',      '📈'),
    ('Sports',        'sports',        '⚽'),
    ('Entertainment', 'entertainment', '🎬'),
    ('Politics',      'politics',      '🏛️'),
    ('Health',        'health',        '🏥'),
    ('Science',       'science',       '🔬'),
]

ARTICLES = [
    # Technology
    {
        'cat': 'technology',
        'title': 'AI Models Are Reshaping the Future of Software Development',
        'description': 'Artificial intelligence tools are becoming indispensable in modern software engineering — from writing code and debugging to automatically reviewing pull requests.',
        'content': 'The rise of large language models has fundamentally changed how developers approach their daily work. Tools like GitHub Copilot, Cursor, and Claude Code now assist millions of engineers worldwide.\n\nStudies show developers using AI assistants complete tasks 55 % faster on average. The impact is greatest for boilerplate generation, test writing, and documentation.\n\nExperts caution that human oversight remains essential — AI tools can introduce subtle bugs and require careful review before production deployment.',
        'image_url': 'https://images.unsplash.com/photo-1677442135703-1787eea5ce01?w=800&q=80',
        'source': 'Tech Insider',
    },
    {
        'cat': 'technology',
        'title': 'Quantum Computing Hits 1,000-Qubit Milestone',
        'description': 'Scientists unveiled a groundbreaking quantum processor capable of performing calculations that would take classical computers millions of years.',
        'content': 'A team of researchers demonstrated a quantum processor with over 1,000 stable qubits, marking a significant leap in the field. The processor maintained quantum coherence for unprecedented durations, solving complex optimisation problems in seconds.\n\nThis breakthrough could revolutionise drug discovery, financial modelling, and climate simulation.',
        'image_url': 'https://images.unsplash.com/photo-1635070041078-e363dbe005cb?w=800&q=80',
        'source': 'Science Daily',
    },
    # Business
    {
        'cat': 'business',
        'title': 'Global Markets Surge as Inflation Hits Two-Year Low',
        'description': 'Stock markets worldwide rallied strongly after new data confirmed inflation has fallen to its lowest point in over two years, raising hopes for interest rate cuts.',
        'content': 'Major indices including the S&P 500, FTSE 100, and Nikkei all posted significant gains following consumer price data that came in below analyst expectations.\n\nThe Federal Reserve signalled it may begin cutting rates as early as next quarter, sending bond yields lower and boosting equities globally.',
        'image_url': 'https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=800&q=80',
        'source': 'Financial Times',
    },
    {
        'cat': 'business',
        'title': 'Electric Vehicle Startups Attract Record Investment in 2025',
        'description': 'Venture capital investment in EV companies has hit an all-time high, with billions flowing into battery technology and charging infrastructure.',
        'content': 'The electric vehicle sector attracted over $45 billion in VC investment in H1 2025, surpassing the entire prior year. Key areas include solid-state batteries, ultra-fast charging, and autonomous driving systems.',
        'image_url': 'https://images.unsplash.com/photo-1593941707882-a5bba14938c7?w=800&q=80',
        'source': 'Bloomberg',
    },
    # Sports
    {
        'cat': 'sports',
        'title': 'India Claims Historic Test Series Victory in Australia',
        'description': 'The Indian cricket team secured a landmark Test series win on Australian soil, completing a dominant performance across all five matches.',
        'content': 'India clinched the series with a comprehensive victory in the fifth Test at the SCG. The win is being described as one of the greatest achievements in Indian cricket history.',
        'image_url': 'https://images.unsplash.com/photo-1540747913346-19212a4b423a?w=800&q=80',
        'source': 'ESPN Cricinfo',
    },
    {
        'cat': 'sports',
        'title': "Champions League Final Set for Epic Clash Between Europe's Giants",
        'description': "Two of Europe's most decorated clubs will meet in a blockbuster Champions League final promising an unforgettable night of football.",
        'content': 'Ticket demand has broken all previous records, with over 12 million applications received for the 80,000 available seats. Both managers have hinted at tactical surprises.',
        'image_url': 'https://images.unsplash.com/photo-1574629810360-7efbbe195018?w=800&q=80',
        'source': 'UEFA',
    },
    # Entertainment
    {
        'cat': 'entertainment',
        'title': 'Bollywood Blockbuster Breaks All-Time Box Office Records',
        'description': 'The latest big-budget Indian production has shattered domestic and international box office records within its first week of release.',
        'content': 'The film grossed over ₹800 crore in its opening week, eclipsing all previous records and signalling a new era for Indian cinema on the global stage.',
        'image_url': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=800&q=80',
        'source': 'Box Office India',
    },
    # Health
    {
        'cat': 'health',
        'title': 'Breakthrough Cancer Treatment Shows 90 % Success Rate in Trials',
        'description': 'A revolutionary immunotherapy approach has demonstrated remarkable results in late-stage clinical trials, offering new hope for patients with previously untreatable cancers.',
        'content': 'Researchers reported a 90 % remission rate in patients with advanced-stage solid tumours using a novel combination of CAR-T cell therapy and targeted immunotherapy.\n\nRegulatory approval is being fast-tracked in multiple countries, with the therapy potentially available within 18 months.',
        'image_url': 'https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?w=800&q=80',
        'source': 'The Lancet',
    },
    {
        'cat': 'health',
        'title': 'New Study Links Daily Walking to Lower Dementia Risk',
        'description': 'Research involving 78,000 participants found that walking just 9,800 steps a day is associated with a 50 % reduction in dementia risk.',
        'content': 'The landmark study, published in JAMA Neurology, tracked participants over 7 years using wrist-worn accelerometers. Benefits plateaued around 10,000 steps, making that the optimal daily target.',
        'image_url': 'https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=800&q=80',
        'source': 'JAMA Neurology',
    },
    # Science
    {
        'cat': 'science',
        'title': "Webb Telescope Captures Universe's Earliest Galaxies in Stunning Detail",
        'description': "The James Webb Space Telescope produced the most detailed images yet of galaxies formed just 300 million years after the Big Bang.",
        'content': 'NASA scientists released images from Webb showing galaxy clusters from the universe\'s infancy in extraordinary detail. The images reveal complex, unexpected structures that challenge existing models of early universe formation.',
        'image_url': 'https://images.unsplash.com/photo-1462331940025-496dfbfc7564?w=800&q=80',
        'source': 'NASA',
    },
    # Politics
    {
        'cat': 'politics',
        'title': 'G20 Nations Agree on Historic Climate Finance Deal',
        'description': 'Leaders of the world\'s 20 largest economies reached a landmark agreement to mobilise $500 billion annually for climate adaptation in developing nations.',
        'content': 'The deal, brokered after marathon overnight negotiations, commits industrialised nations to triple their climate finance contributions by 2030. Developing nations hailed it as a turning point.',
        'image_url': 'https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?w=800&q=80',
        'source': 'Reuters',
    },
]


class Command(BaseCommand):
    help = 'Seeds the database with categories and sample news articles.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.MIGRATE_HEADING('\n🌱  Seeding getUpdated database...\n'))

        # ── Categories ─────────────────────────────────────────────────────
        cat_map = {}
        for name, slug, icon in CATEGORIES:
            obj, created = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'icon': icon},
            )
            # update icon in case it changed
            if not created and obj.icon != icon:
                obj.icon = icon; obj.save()
            cat_map[slug] = obj
            status = '✅ created' if created else '⏭  exists'
            self.stdout.write(f'  Category {status}: {icon} {name}')

        self.stdout.write('')

        # ── Default author ─────────────────────────────────────────────────
        editor, _ = User.objects.get_or_create(
            username='editor',
            defaults={'email': 'editor@getupdated.com', 'first_name': 'News', 'last_name': 'Editor'},
        )

        # ── Articles ───────────────────────────────────────────────────────
        for data in ARTICLES:
            cat = cat_map.get(data['cat'])
            obj, created = Article.objects.get_or_create(
                title=data['title'],
                defaults={
                    'description': data['description'],
                    'content':     data.get('content', ''),
                    'image_url':   data.get('image_url', ''),
                    'category':    cat,
                    'author':      editor,
                    'source':      data.get('source', ''),
                    'is_published': True,
                },
            )
            status = '✅ created' if created else '⏭  exists'
            self.stdout.write(f'  Article {status}: {obj.title[:60]}')

        self.stdout.write(self.style.SUCCESS(
            '\n🎉  Done!  Run:  python manage.py createsuperuser  then  python manage.py runserver\n'
        ))
