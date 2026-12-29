from django.core.management.base import BaseCommand
from assessments.models import Question, QuestionOption, CareerPath, Dimension


class Command(BaseCommand):
    help = 'Seeds the database with 5-dimensional Ikigai questions and curated career paths.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding Ikigai questions and career paths...')

        questions_data = [
            # 1. INTERESTS (Core MCQ)
            {
                'dimension': Dimension.INTERESTS,
                'question_type': 'mcq',
                'text': 'When you have free time to learn or build something on your own, what draws you in the most?',
                'hint': 'Choose the option that feels most natural. Your next question will adapt to this choice.',
                'order': 1,
                'trigger_option_tag': '',
                'options': [
                    ('Solving technical puzzles, writing code, or analyzing data', 'analytical', 5),
                    ('Designing visuals, writing stories, or creating digital experiences', 'creative', 5),
                    ('Helping others, mentoring, or organizing people around a shared goal', 'people', 5),
                    ('Building business ideas, researching markets, or planning projects', 'strategy', 5),
                ],
            },
            # 1b. INTERESTS (Dynamic Follow-ups based on Q1 tag)
            {
                'dimension': Dimension.INTERESTS,
                'question_type': 'descriptive',
                'text': 'You lean toward analytical problem-solving! Describe a technical problem, code project, or puzzle you genuinely enjoyed figuring out.',
                'hint': 'Write at least 20 characters so the AI analyzer can understand your specific interests.',
                'order': 2,
                'trigger_option_tag': 'analytical',
                'options': [],
            },
            {
                'dimension': Dimension.INTERESTS,
                'question_type': 'descriptive',
                'text': 'You lean toward creative work! Describe something you designed, wrote, or created that made you feel proud.',
                'hint': 'Write at least 20 characters so the AI analyzer can understand your creative style.',
                'order': 2,
                'trigger_option_tag': 'creative',
                'options': [],
            },
            {
                'dimension': Dimension.INTERESTS,
                'question_type': 'descriptive',
                'text': 'You lean toward working with people! Describe a time you helped, taught, or led someone and felt energized.',
                'hint': 'Write at least 20 characters so the AI analyzer can understand how you connect with others.',
                'order': 2,
                'trigger_option_tag': 'people',
                'options': [],
            },
            {
                'dimension': Dimension.INTERESTS,
                'question_type': 'descriptive',
                'text': 'You lean toward strategy and planning! Describe a project, event, or idea you planned from start to finish.',
                'hint': 'Write at least 20 characters so the AI analyzer can understand how you think strategically.',
                'order': 2,
                'trigger_option_tag': 'strategy',
                'options': [],
            },
            # 2. STRENGTHS
            {
                'dimension': Dimension.STRENGTHS,
                'question_type': 'mcq',
                'text': 'Which of these strengths do friends, classmates, or teammates most often come to you for?',
                'hint': 'Pick the area where people already trust your judgment or skills.',
                'order': 3,
                'trigger_option_tag': '',
                'options': [
                    ('Breaking down complex problems into logical steps', 'analytical', 5),
                    ('Explaining ideas clearly or presenting to a group', 'people', 4),
                    ('Making things look clean, intuitive, and user-friendly', 'creative', 4),
                    ('Keeping tasks organized and making sure deadlines are met', 'strategy', 4),
                ],
            },
            {
                'dimension': Dimension.STRENGTHS,
                'question_type': 'descriptive',
                'text': 'What is one skill or subject you picked up faster than you expected, and how did you practice it?',
                'hint': 'Concrete examples help us identify both your current strengths and your next skill gaps.',
                'order': 4,
                'trigger_option_tag': '',
                'options': [],
            },
            # 3. VALUES
            {
                'dimension': Dimension.VALUES,
                'question_type': 'mcq',
                'text': 'What matters most to you in your future career?',
                'hint': 'Think about what would make your work feel meaningful 5 years from now.',
                'order': 5,
                'trigger_option_tag': '',
                'options': [
                    ('Solving real-world problems that positively impact society', 'impact', 5),
                    ('Working on cutting-edge technology and continuous learning', 'innovation', 5),
                    ('Having flexibility, independence, and creative freedom', 'autonomy', 4),
                    ('Strong financial growth, stability, and clear career progression', 'stability', 4),
                ],
            },
            # 4. OPPORTUNITIES
            {
                'dimension': Dimension.OPPORTUNITIES,
                'question_type': 'mcq',
                'text': 'Which real-world industry or opportunity area excites you the most right now?',
                'hint': 'Consider both what the world needs and where you can be rewarded well.',
                'order': 6,
                'trigger_option_tag': '',
                'options': [
                    ('Software Engineering, AI, and Data-Driven Products', 'software_ai', 5),
                    ('Product Design, UX Research, and Digital Media', 'product_ux', 4),
                    ('Education, Healthcare, or Sustainability Technology', 'edtech_health', 5),
                    ('FinTech, Entrepreneurship, and Tech Consulting', 'fintech_biz', 4),
                ],
            },
            # 5. SUGGESTED DIRECTIONS
            {
                'dimension': Dimension.DIRECTIONS,
                'question_type': 'descriptive',
                'text': 'If you could test-drive any career role for 6 months with zero fear of failure, what would it be and why?',
                'hint': 'Be honest—this connects your ambitions with realistic next steps and skills to build.',
                'order': 7,
                'trigger_option_tag': '',
                'options': [],
            },
        ]

        created_q = 0
        for q_data in questions_data:
            options_list = q_data.pop('options')
            question, created = Question.objects.get_or_create(
                text=q_data['text'],
                defaults=q_data,
            )
            if created:
                created_q += 1
                for label, tag, weight in options_list:
                    QuestionOption.objects.create(
                        question=question,
                        label=label,
                        tag=tag,
                        score_weight=weight,
                    )

        careers_data = [
            {
                'title': 'Full-Stack Software Engineer',
                'summary': 'Builds end-to-end web applications, APIs, and databases that power modern digital products.',
                'primary_dimension': Dimension.STRENGTHS,
                'required_skills': 'Python, Django, JavaScript, SQL, REST APIs, Git, Cloud Deployment',
                'tags': 'analytical, software_ai, innovation',
            },
            {
                'title': 'AI / Machine Learning Engineer',
                'summary': 'Designs and integrates intelligent models, LLM pipelines, and data-driven automation into real applications.',
                'primary_dimension': Dimension.INTERESTS,
                'required_skills': 'Python, Data Structures, Machine Learning, LLM APIs, SQL, Statistics',
                'tags': 'analytical, software_ai, innovation',
            },
            {
                'title': 'Product Designer (UI/UX)',
                'summary': 'Crafts intuitive, accessible, and visually polished interfaces by combining user empathy with design systems.',
                'primary_dimension': Dimension.INTERESTS,
                'required_skills': 'Figma, Wireframing, HTML/CSS, User Research, Prototyping, Accessibility',
                'tags': 'creative, product_ux, autonomy',
            },
            {
                'title': 'Technical Product Manager',
                'summary': 'Bridges engineering, design, and business strategy to decide what to build and why it matters to users.',
                'primary_dimension': Dimension.DIRECTIONS,
                'required_skills': 'Product Strategy, Data Analysis, Communication, Agile, Technical Literacy',
                'tags': 'strategy, people, fintech_biz, impact',
            },
            {
                'title': 'Data Analyst / Business Intelligence Engineer',
                'summary': 'Transforms raw datasets into clear dashboards and actionable insights for decision-makers.',
                'primary_dimension': Dimension.OPPORTUNITIES,
                'required_skills': 'SQL, Python, Data Visualization, Statistics, Excel, Storytelling',
                'tags': 'analytical, strategy, stability, fintech_biz',
            },
            {
                'title': 'EdTech / HealthTech Solutions Engineer',
                'summary': 'Applies software engineering and human-centered thinking to solve high-impact problems in learning or healthcare.',
                'primary_dimension': Dimension.VALUES,
                'required_skills': 'Full-Stack Development, APIs, Domain Empathy, Security, Testing',
                'tags': 'people, impact, edtech_health, analytical',
            },
        ]

        created_c = 0
        for c_data in careers_data:
            _, created = CareerPath.objects.get_or_create(
                title=c_data['title'],
                defaults=c_data,
            )
            if created:
                created_c += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Done! Added {created_q} questions and {created_c} career paths.'
            )
        )