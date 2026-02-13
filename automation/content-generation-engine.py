"""
Content Generation Engine for AIFlow.to Social Signal Loop
AI-powered content creation with brand voice persona implementation
"""

import asyncio
import json
import openai
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import logging
from enum import Enum
import random

class ContentType(Enum):
    SHORT_VIDEO = "short_video"
    THREAD = "thread"
    QUICK_TIP = "quick_tip"
    TUTORIAL = "tutorial"
    INSIGHT_POST = "insight_post"
    CASE_STUDY = "case_study"

class Platform(Enum):
    TIKTOK = "tiktok"
    TWITTER = "twitter"
    LINKEDIN = "linkedin"
    REDDIT = "reddit"

@dataclass
class ContentRequest:
    """Content generation request structure"""
    trend: str
    platform: Platform
    content_type: ContentType
    angle: str
    urgency: str
    brand_fit_score: float
    keywords: List[str]
    target_audience: str
    call_to_action: str

@dataclass
class GeneratedContent:
    """Generated content structure"""
    id: str
    platform: Platform
    content_type: ContentType
    title: str
    body: str
    hashtags: List[str]
    call_to_action: str
    media_requirements: List[str]
    engagement_prompts: List[str]
    approval_status: str
    created_at: datetime
    metadata: Dict

class ContentGenerationEngine:
    """AI-powered content generation with brand voice implementation"""
    
    def __init__(self, config_path: str = "../config/content-config.json"):
        self.config = self._load_config(config_path)
        self.brand_voice = self._load_brand_voice()
        self.content_templates = self._load_content_templates()
        self.logger = self._setup_logging()
        self.approval_queue = []
        
        # Initialize OpenAI client (would use actual API key)
        # openai.api_key = self.config["openai_api_key"]
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """Default configuration if file not found"""
        return {
            "openai_api_key": "your_openai_api_key",
            "content_generation_model": "gpt-4",
            "approval_required": True,
            "max_daily_posts": {
                "tiktok": 5,
                "twitter": 12,
                "linkedin": 2,
                "reddit": 3
            },
            "brand_guidelines": {
                "min_quality_score": 0.8,
                "brand_safety_filters": True,
                "fact_checking": True
            }
        }
    
    def _load_brand_voice(self) -> Dict:
        """Load brand voice persona configuration"""
        try:
            with open("../config/brand-voice-persona.json", 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return self._get_default_brand_voice()
    
    def _get_default_brand_voice(self) -> Dict:
        """Default brand voice if file not found"""
        return {
            "persona": {
                "name": "AIFlow Expert",
                "tone": "Professional yet conversational",
                "style": "Helpful, innovative, approachable"
            },
            "content_mix": {
                "educational": 70,
                "promotional": 20,
                "community": 10
            }
        }
    
    def _load_content_templates(self) -> Dict:
        """Load content templates for different platforms and types"""
        return {
            "tiktok": {
                "short_video": {
                    "hook_templates": [
                        "Stop doing {old_way} manually! Try this AI workflow instead 🤖",
                        "This {problem} is costing you hours. Here's the AI solution 💡",
                        "POV: You just discovered this AI workflow hack that saves 10 hours/week ⏰"
                    ],
                    "body_structure": "Problem → Solution → Benefit → CTA",
                    "cta_templates": [
                        "Try AIFlow for free! Link in bio",
                        "Transform your workflow with AI - tap the link",
                        "Want more AI productivity tips? Follow @aiflow"
                    ]
                }
            },
            "twitter": {
                "thread": {
                    "hook_templates": [
                        "Here's how to automate {process} with AI in 5 steps 🧵",
                        "I analyzed 100+ AI workflows. Here's what actually works 👇",
                        "{Myth} about AI productivity is wrong. Here's the truth 👇"
                    ],
                    "body_structure": "Hook → Point 1 → Point 2 → Point 3 → Conclusion → CTA",
                    "cta_templates": [
                        "Get the full guide: aiflow.to/guide",
                        "Try these workflows: aiflow.to",
                        "Share your biggest AI win below 👇"
                    ]
                },
                "quick_tip": {
                    "hook_templates": [
                        "Quick AI tip: {tip}",
                        "Save 1 hour today with this AI hack ⚡",
                        "AI workflow secret: {secret}"
                    ],
                    "body_structure": "Tip → How to implement → Result",
                    "cta_templates": [
                        "More tips: aiflow.to/tips",
                        "Try it yourself: aiflow.to",
                        "Works every time! 🚀"
                    ]
                }
            },
            "linkedin": {
                "insight_post": {
                    "hook_templates": [
                        "The future of {industry} is AI-driven. Here's why:",
                        "I've been implementing AI workflows for {years} years. Here's what I've learned:",
                        "{Statistic} of businesses are still doing {process} manually. Here's how to change that:"
                    ],
                    "body_structure": "Problem Context → Analysis → Solution → Business Impact → CTA",
                    "cta_templates": [
                        "Ready to transform your business? Visit aiflow.to",
                        "Let's discuss your AI strategy: aiflow.to/consult",
                        "Share your AI transformation story below 👇"
                    ]
                }
            }
        }
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('content_generation.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    async def generate_content(self, content_request: ContentRequest) -> GeneratedContent:
        """Main content generation method"""
        self.logger.info(f"Generating content for trend: {content_request.trend}")
        
        # Generate content based on platform and type
        if content_request.content_type == ContentType.SHORT_VIDEO:
            content = await self._generate_short_video(content_request)
        elif content_request.content_type == ContentType.THREAD:
            content = await self._generate_thread(content_request)
        elif content_request.content_type == ContentType.QUICK_TIP:
            content = await self._generate_quick_tip(content_request)
        elif content_request.content_type == ContentType.INSIGHT_POST:
            content = await self._generate_insight_post(content_request)
        else:
            content = await self._generate_general_content(content_request)
        
        # Apply brand voice persona
        content = await self._apply_brand_voice(content, content_request)
        
        # Quality check
        quality_score = await self._quality_check(content, content_request)
        
        # Set approval status
        if quality_score >= self.config["brand_guidelines"]["min_quality_score"]:
            content.approval_status = "auto_approved" if not self.config["approval_required"] else "pending_approval"
        else:
            content.approval_status = "needs_revision"
        
        return content
    
    async def _generate_short_video(self, request: ContentRequest) -> GeneratedContent:
        """Generate short video content (TikTok style)"""
        templates = self.content_templates["tiktok"]["short_video"]
        hook = random.choice(templates["hook_templates"]).format(
            old_way=request.keywords[0] if request.keywords else "manual work",
            problem=request.keywords[0] if request.keywords else "workflow inefficiency"
        )
        
        # Generate script using AI (simulated)
        script = self._generate_ai_script(request, hook, templates["body_structure"])
        cta = random.choice(templates["cta_templates"])
        
        return GeneratedContent(
            id=f"video_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            platform=request.platform,
            content_type=request.content_type,
            title=hook,
            body=script,
            hashtags=self._generate_hashtags(request.platform, request.keywords),
            call_to_action=cta,
            media_requirements=["15-60 second video", "trending audio", "text overlays"],
            engagement_prompts=["Comment your biggest workflow challenge", "Save this for later!"],
            approval_status="pending",
            created_at=datetime.now(),
            metadata={"trend": request.trend, "urgency": request.urgency}
        )
    
    async def _generate_thread(self, request: ContentRequest) -> GeneratedContent:
        """Generate Twitter thread content"""
        templates = self.content_templates["twitter"]["thread"]
        hook = random.choice(templates["hook_templates"]).format(
            process=request.keywords[0] if request.keywords else "your workflow",
            myth=request.keywords[0] if request.keywords else "AI complexity"
        )
        
        # Generate thread points
        thread_points = self._generate_thread_points(request, hook)
        cta = random.choice(templates["cta_templates"])
        
        return GeneratedContent(
            id=f"thread_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            platform=request.platform,
            content_type=request.content_type,
            title=hook,
            body=thread_points,
            hashtags=self._generate_hashtags(request.platform, request.keywords),
            call_to_action=cta,
            media_requirements=["Thread graphics", "chart visuals"],
            engagement_prompts=["What's your biggest AI workflow win?", "Retweet if this helps!"],
            approval_status="pending",
            created_at=datetime.now(),
            metadata={"trend": request.trend, "thread_length": len(thread_points.split('\n\n'))}
        )
    
    async def _generate_quick_tip(self, request: ContentRequest) -> GeneratedContent:
        """Generate quick tip content for Twitter"""
        templates = self.content_templates["twitter"]["quick_tip"]
        hook = random.choice(templates["hook_templates"]).format(
            tip=request.keywords[0] if request.keywords else "AI automation",
            secret=request.keywords[0] if request.keywords else "workflow optimization"
        )
        
        # Generate tip content
        tip_content = self._generate_tip_content(request, hook, templates["body_structure"])
        cta = random.choice(templates["cta_templates"])
        
        return GeneratedContent(
            id=f"tip_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            platform=request.platform,
            content_type=request.content_type,
            title=hook,
            body=tip_content,
            hashtags=self._generate_hashtags(request.platform, request.keywords),
            call_to_action=cta,
            media_requirements=["Simple graphic", "screenshot"],
            engagement_prompts=["Try it and let me know!", "Save this tip!"],
            approval_status="pending",
            created_at=datetime.now(),
            metadata={"trend": request.trend, "character_count": len(tip_content)}
        )
    
    async def _generate_insight_post(self, request: ContentRequest) -> GeneratedContent:
        """Generate LinkedIn insight post"""
        templates = self.content_templates["linkedin"]["insight_post"]
        hook = random.choice(templates["hook_templates"]).format(
            industry=request.target_audience,
            years="5",
            statistic="80%",
            process=request.keywords[0] if request.keywords else "data analysis"
        )
        
        # Generate insight content
        insight_content = self._generate_insight_content(request, hook, templates["body_structure"])
        cta = random.choice(templates["cta_templates"])
        
        return GeneratedContent(
            id=f"insight_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            platform=request.platform,
            content_type=request.content_type,
            title=hook,
            body=insight_content,
            hashtags=self._generate_hashtags(request.platform, request.keywords),
            call_to_action=cta,
            media_requirements=["Professional graphic", "data visualization"],
            engagement_prompts=["What's your take on this?", "Share your experience below"],
            approval_status="pending",
            created_at=datetime.now(),
            metadata={"trend": request.trend, "word_count": len(insight_content.split())}
        )
    
    def _generate_ai_script(self, request: ContentRequest, hook: str, structure: str) -> str:
        """Generate AI-powered script content"""
        # Simulated AI generation - would use OpenAI API
        problem = request.keywords[0] if request.keywords else "manual workflow"
        solution = "AI-powered automation with AIFlow"
        benefit = "Save 10+ hours per week"
        
        script = f"""
🎬 {hook}

🔥 THE PROBLEM:
{problem} is costing you time and energy every single day...

💡 THE SOLUTION:
{solution} transforms how you work in minutes, not hours.

⚡ THE BENEFIT:
{benefit} and focus on what matters most.

Ready to transform your workflow? Link in bio! 🚀
        """.strip()
        
        return script
    
    def _generate_thread_points(self, request: ContentRequest, hook: str) -> str:
        """Generate Twitter thread points"""
        points = [
            "1/ Understanding the problem is key. Most people try to solve symptoms instead of root causes.",
            "2/ AI workflow automation isn't about replacing humans - it's about augmenting our capabilities.",
            "3/ Start small. Automate one process, see results, then expand.",
            "4/ Measure everything. Time saved, error reduction, quality improvement.",
            "5/ The ROI is massive when done right. We're seeing 10x productivity gains."
        ]
        
        return '\n\n'.join(points)
    
    def _generate_tip_content(self, request: ContentRequest, hook: str, structure: str) -> str:
        """Generate quick tip content"""
        tip = request.keywords[0] if request.keywords else "AI automation"
        implementation = "Set up automated triggers for repetitive tasks"
        result = "Saves 2-3 hours daily"
        
        return f"{hook}\n\n💡 How to implement: {implementation}\n\n🎯 Result: {result}\n\nGame changer! 🚀"
    
    def _generate_insight_content(self, request: ContentRequest, hook: str, structure: str) -> str:
        """Generate LinkedIn insight content"""
        context = "The business landscape is rapidly evolving with AI integration"
        analysis = "Companies embracing AI workflows are seeing 40% faster growth"
        solution = "Strategic AI implementation focused on high-impact processes"
        impact = "Dramatic efficiency gains, cost reduction, and competitive advantage"
        
        return f"""
{hook}

{context}

Here's the analysis:
• {analysis}
• The key is starting with workflows that have the highest time-to-impact ratio
• Most successful companies focus on customer-facing and revenue-generating processes first

The Solution:
{solution}

Business Impact:
{impact}

The question isn't whether to adopt AI workflows - it's how quickly you can implement them effectively.
        """.strip()
    
    def _generate_hashtags(self, platform: Platform, keywords: List[str]) -> List[str]:
        """Generate relevant hashtags for the platform"""
        base_hashtags = {
            "tiktok": ["#AIworkflow", "#productivity", "#automation", "#techhacks", "#aiflow"],
            "twitter": ["#AI", "#workflow", "#automation", "#productivity", "#AIFlow"],
            "linkedin": ["#AI", "#WorkflowAutomation", "#Productivity", "#BusinessEfficiency", "#DigitalTransformation"],
            "reddit": ["AI", "workflow", "automation", "productivity", "efficiency"]
        }
        
        hashtags = base_hashtags.get(platform.value, [])
        
        # Add trend-specific hashtags
        for keyword in keywords[:2]:  # Limit to 2 trend hashtags
            hashtag = f"#{keyword.replace(' ', '').replace('#', '')}"
            if len(hashtag) <= 20 and hashtag not in hashtags:
                hashtags.append(hashtag)
        
        return hashtags[:5]  # Limit to 5 hashtags
    
    async def _apply_brand_voice(self, content: GeneratedContent, request: ContentRequest) -> GeneratedContent:
        """Apply brand voice persona to generated content"""
        persona = self.brand_voice["persona"]
        
        # Adjust tone and style based on brand voice
        brand_voice_adjustments = {
            "tone_words": ["innovative", "practical", "helpful", "forward-thinking"],
            "avoid_words": ["complex", "difficult", "expensive", "complicated"],
            "style_guidelines": ["keep it simple", "focus on benefits", "be encouraging"]
        }
        
        # Apply adjustments (simplified - would use AI for sophisticated voice application)
        for tone_word in brand_voice_adjustments["tone_words"]:
            if tone_word.lower() not in content.body.lower():
                content.body = content.body.replace("great", f"{tone_word} and great")
        
        return content
    
    async def _quality_check(self, content: GeneratedContent, request: ContentRequest) -> float:
        """Perform quality check on generated content"""
        score = 0.0
        
        # Length appropriateness
        if content.platform == Platform.TWITTER:
            if len(content.body) <= 280:
                score += 0.2
        elif content.platform == Platform.LINKEDIN:
            if 100 <= len(content.body) <= 500:
                score += 0.2
        
        # Hashtag relevance
        if len(content.hashtags) >= 3 and len(content.hashtags) <= 5:
            score += 0.2
        
        # Call to action presence
        if content.call_to_action:
            score += 0.2
        
        # Brand alignment
        if "aiflow" in content.call_to_action.lower() or "aiflow" in content.body.lower():
            score += 0.2
        
        # Engagement prompts
        if content.engagement_prompts:
            score += 0.2
        
        return min(score, 1.0)
    
    async def generate_content_batch(self, content_requests: List[ContentRequest]) -> List[GeneratedContent]:
        """Generate multiple content pieces in batch"""
        tasks = [self.generate_content(request) for request in content_requests]
        return await asyncio.gather(*tasks)
    
    async def schedule_content(self, content: GeneratedContent, publish_time: datetime):
        """Schedule content for publishing"""
        # This would integrate with scheduling system
        self.logger.info(f"Scheduling content {content.id} for {publish_time}")
        
        # Add to approval queue if needed
        if content.approval_status == "pending_approval":
            self.approval_queue.append(content)
    
    def get_approval_queue(self) -> List[GeneratedContent]:
        """Get content awaiting approval"""
        return self.approval_queue
    
    def approve_content(self, content_id: str):
        """Approve content for publishing"""
        for content in self.approval_queue:
            if content.id == content_id:
                content.approval_status = "approved"
                self.approval_queue.remove(content)
                self.logger.info(f"Content {content_id} approved for publishing")
                return True
        return False

# Usage example
async def main():
    engine = ContentGenerationEngine()
    
    # Example content request
    request = ContentRequest(
        trend="AI workflow automation",
        platform=Platform.TWITTER,
        content_type=ContentType.THREAD,
        angle="step_by_step_guide",
        urgency="high",
        brand_fit_score=0.9,
        keywords=["AI workflow", "automation", "productivity"],
        target_audience="business professionals",
        call_to_action="Try AIFlow for free"
    )
    
    # Generate content
    content = await engine.generate_content(request)
    print(f"Generated content: {content.title}")
    print(f"Body preview: {content.body[:100]}...")
    print(f"Hashtags: {content.hashtags}")

if __name__ == "__main__":
    asyncio.run(main())