"""
Social Signal Loop Orchestrator for AIFlow.to
Main coordination system for the complete social media automation framework
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import time

# Import all components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'automation'))
from trend_detection_engine import TrendDetectionEngine, Trend
from content_generation_engine import ContentGenerationEngine, ContentRequest, ContentType, Platform
from viral_amplification_pipeline import ViralAmplificationPipeline, ContentMetrics, ContentStatus

class OrchestratorState(Enum):
    INITIALIZING = "initializing"
    MONITORING = "monitoring"
    GENERATING = "generating"
    AMPLIFYING = "amplifying"
    IDLE = "idle"
    ERROR = "error"

class ResponseUrgency(Enum):
    IMMEDIATE = "immediate"  # <30 minutes
    HIGH = "high"  # <1 hour
    MEDIUM = "medium"  # <3 hours
    LOW = "low"  # <24 hours

@dataclass
class TrendResponse:
    """Trend response tracking"""
    trend_id: str
    trend_keyword: str
    detected_at: datetime
    response_urgency: ResponseUrgency
    content_generated: bool
    published_at: Optional[datetime]
    amplification_status: str
    metrics: Optional[Dict]

class SocialSignalLoopOrchestrator:
    """Main orchestrator for the complete social signal loop"""
    
    def __init__(self, config_path: str = "../config/orchestrator-config.json"):
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()
        self.state = OrchestratorState.INITIALIZING
        
        # Initialize components
        self.trend_detector = None
        self.content_generator = None
        self.amplification_pipeline = None
        
        # Tracking variables
        self.active_trends = {}
        self.trend_responses = {}
        self.performance_metrics = {}
        self.last_cycle_time = None
        self.response_times = []
        
        # Timing configuration
        self.cycle_interval = self.config.get("cycle_interval", 300)  # 5 minutes
        self.immediate_response_threshold = self.config.get("immediate_response_threshold", 0.9)
        self.high_response_threshold = self.config.get("high_response_threshold", 0.8)
        
    def _load_config(self, config_path: str) -> Dict:
        """Load orchestrator configuration"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """Default configuration"""
        return {
            "cycle_interval": 300,  # 5 minutes
            "immediate_response_threshold": 0.9,
            "high_response_threshold": 0.8,
            "medium_response_threshold": 0.7,
            "max_daily_posts": {
                "tiktok": 5,
                "twitter": 12,
                "linkedin": 2,
                "reddit": 3
            },
            "response_time_targets": {
                "immediate": 30,  # minutes
                "high": 60,  # minutes
                "medium": 180,  # minutes
                "low": 1440  # minutes
            },
            "quality_thresholds": {
                "min_virality_score": 0.7,
                "min_relevance_score": 0.6,
                "min_brand_fit": 0.8
            },
            "budget_constraints": {
                "daily_spend_limit": 100.0,
                "per_content_budget": 50.0,
                "viral_content_boost": 100.0
            }
        }
    
    def _setup_logging(self) -> logging.Logger:
        """Setup comprehensive logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('social_signal_loop.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    async def initialize(self):
        """Initialize all components and start the loop"""
        try:
            self.logger.info("Initializing Social Signal Loop Orchestrator...")
            
            # Initialize components
            self.trend_detector = TrendDetectionEngine()
            self.content_generator = ContentGenerationEngine()
            self.amplification_pipeline = ViralAmplificationPipeline()
            
            # Start component initialization
            await self.trend_detector.initialize()
            self.logger.info("Trend Detection Engine initialized")
            
            self.logger.info("Content Generation Engine initialized")
            self.logger.info("Viral Amplification Pipeline initialized")
            
            # Load existing performance data
            await self._load_performance_data()
            
            self.state = OrchestratorState.MONITORING
            self.logger.info("Social Signal Loop Orchestrator initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize orchestrator: {e}")
            self.state = OrchestratorState.ERROR
            raise
    
    async def start_social_signal_loop(self):
        """Start the main social signal loop"""
        self.logger.info("Starting Social Signal Loop...")
        
        while True:
            try:
                cycle_start = time.time()
                
                # Execute full cycle
                await self._execute_cycle()
                
                # Calculate cycle time
                cycle_time = time.time() - cycle_start
                self.last_cycle_time = cycle_time
                
                self.logger.info(f"Cycle completed in {cycle_time:.2f} seconds")
                
                # Wait for next cycle
                await asyncio.sleep(self.cycle_interval)
                
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}")
                self.state = OrchestratorState.ERROR
                await asyncio.sleep(60)  # Wait 1 minute before retry
    
    async def _execute_cycle(self):
        """Execute one complete cycle of the social signal loop"""
        self.logger.info("Starting new cycle...")
        
        # Phase 1: Trend Detection
        self.state = OrchestratorState.MONITORING
        trends = await self._detect_trends()
        
        if not trends:
            self.logger.info("No new trends detected")
            self.state = OrchestratorState.IDLE
            return
        
        self.logger.info(f"Detected {len(trends)} relevant trends")
        
        # Phase 2: Content Generation
        self.state = OrchestratorState.GENERATING
        content_requests = await self._create_content_requests(trends)
        generated_content = await self._generate_content(content_requests)
        
        self.logger.info(f"Generated {len(generated_content)} content pieces")
        
        # Phase 3: Content Publication
        published_content = await self._publish_content(generated_content)
        
        self.logger.info(f"Published {len(published_content)} content pieces")
        
        # Phase 4: Amplification
        self.state = OrchestratorState.AMPLIFYING
        await self._execute_amplification(published_content)
        
        # Phase 5: Performance Monitoring
        await self._monitor_performance()
        
        self.state = OrchestratorState.IDLE
        
    async def _detect_trends(self) -> List[Trend]:
        """Detect new trends across platforms"""
        self.logger.info("Detecting trends...")
        
        try:
            trends = await self.trend_detector.detect_trends()
            
            # Filter out already processed trends
            new_trends = []
            for trend in trends:
                trend_key = f"{trend.platform}_{trend.keyword}"
                if trend_key not in self.active_trends:
                    self.active_trends[trend_key] = {
                        "trend": trend,
                        "detected_at": datetime.now(),
                        "status": "detected"
                    }
                    new_trends.append(trend)
            
            return new_trends
            
        except Exception as e:
            self.logger.error(f"Error detecting trends: {e}")
            return []
    
    async def _create_content_requests(self, trends: List[Trend]) -> List[ContentRequest]:
        """Create content requests from trends"""
        content_requests = []
        
        for trend in trends:
            try:
                # Determine urgency based on virality and relevance
                urgency = self._calculate_response_urgency(trend)
                
                # Create content requests for different platforms
                platforms = self._select_platforms_for_trend(trend)
                
                for platform in platforms:
                    content_type = self._select_content_type(trend, platform)
                    angle = self._determine_content_angle(trend)
                    
                    request = ContentRequest(
                        trend=trend.keyword,
                        platform=platform,
                        content_type=content_type,
                        angle=angle,
                        urgency=urgency.value,
                        brand_fit_score=trend.relevance_score,
                        keywords=[trend.keyword],
                        target_audience=self._get_target_audience(platform),
                        call_to_action=self._get_cta_for_platform(platform)
                    )
                    
                    content_requests.append(request)
                
                # Track trend response
                trend_key = f"{trend.platform}_{trend.keyword}"
                self.trend_responses[trend_key] = TrendResponse(
                    trend_id=trend_key,
                    trend_keyword=trend.keyword,
                    detected_at=datetime.now(),
                    response_urgency=urgency,
                    content_generated=False,
                    published_at=None,
                    amplification_status="pending",
                    metrics=None
                )
                
            except Exception as e:
                self.logger.error(f"Error creating content request for trend {trend.keyword}: {e}")
        
        return content_requests
    
    def _calculate_response_urgency(self, trend: Trend) -> ResponseUrgency:
        """Calculate response urgency based on trend metrics"""
        combined_score = (trend.virality_score * 0.6 + trend.relevance_score * 0.4)
        
        if combined_score >= self.immediate_response_threshold:
            return ResponseUrgency.IMMEDIATE
        elif combined_score >= self.high_response_threshold:
            return ResponseUrgency.HIGH
        elif combined_score >= self.config["medium_response_threshold"]:
            return ResponseUrgency.MEDIUM
        else:
            return ResponseUrgency.LOW
    
    def _select_platforms_for_trend(self, trend: Trend) -> List[Platform]:
        """Select optimal platforms for the trend"""
        platforms = []
        
        # Always include the originating platform
        if trend.platform == "tiktok":
            platforms.append(Platform.TIKTOK)
        elif trend.platform == "twitter":
            platforms.append(Platform.TWITTER)
        elif trend.platform == "reddit":
            platforms.append(Platform.TWITTER)  # Cross-post Reddit trends to Twitter
        elif trend.platform == "linkedin":
            platforms.append(Platform.LINKEDIN)
        
        # Add complementary platforms based on trend type
        if "workflow" in trend.keyword.lower() or "automation" in trend.keyword.lower():
            if Platform.LINKEDIN not in platforms:
                platforms.append(Platform.LINKEDIN)
        
        if "hack" in trend.keyword.lower() or "tip" in trend.keyword.lower():
            if Platform.TIKTOK not in platforms and Platform.TWITTER not in platforms:
                platforms.extend([Platform.TIKTOK, Platform.TWITTER])
        
        return platforms[:2]  # Limit to 2 platforms per trend to avoid spam
    
    def _select_content_type(self, trend: Trend, platform: Platform) -> ContentType:
        """Select optimal content type for platform and trend"""
        if platform == Platform.TIKTOK:
            return ContentType.SHORT_VIDEO
        elif platform == Platform.TWITTER:
            return ContentType.THREAD if "workflow" in trend.keyword.lower() else ContentType.QUICK_TIP
        elif platform == Platform.LINKEDIN:
            return ContentType.INSIGHT_POST
        else:
            return ContentType.TUTORIAL
    
    def _determine_content_angle(self, trend: Trend) -> str:
        """Determine content angle based on trend"""
        if "hack" in trend.keyword.lower():
            return "quick_win_solution"
        elif "workflow" in trend.keyword.lower():
            return "step_by_step_guide"
        elif "AI" in trend.keyword:
            return "innovation_spotlight"
        elif "productivity" in trend.keyword.lower():
            return "efficiency_improvement"
        else:
            return "general_insight"
    
    def _get_target_audience(self, platform: Platform) -> str:
        """Get target audience for platform"""
        audience_map = {
            Platform.TIKTOK: "young professionals, tech enthusiasts",
            Platform.TWITTER: "tech professionals, entrepreneurs",
            Platform.LINKEDIN: "business leaders, decision makers",
            Platform.REDDIT: "tech communities, productivity enthusiasts"
        }
        return audience_map.get(platform, "general audience")
    
    def _get_cta_for_platform(self, platform: Platform) -> str:
        """Get call-to-action for platform"""
        cta_map = {
            Platform.TIKTOK: "Try AIFlow for free! Link in bio",
            Platform.TWITTER: "Transform your workflow: aiflow.to",
            Platform.LINKEDIN: "Ready to optimize your business? Visit aiflow.to",
            Platform.REDDIT: "Check out AIFlow for workflow automation"
        }
        return cta_map.get(platform, "Learn more at aiflow.to")
    
    async def _generate_content(self, content_requests: List[ContentRequest]) -> List[Any]:
        """Generate content for all requests"""
        generated_content = []
        
        # Sort by urgency
        content_requests.sort(key=lambda x: x.urgency)
        
        for request in content_requests:
            try:
                # Generate content
                content = await self.content_generator.generate_content(request)
                generated_content.append(content)
                
                # Update trend response
                trend_key = next((k for k, v in self.trend_responses.items() 
                                if v.trend_keyword == request.trend), None)
                if trend_key:
                    self.trend_responses[trend_key].content_generated = True
                
                # Calculate response time
                response_time = datetime.now() - self.trend_responses[trend_key].detected_at
                self.response_times.append(response_time.total_seconds() / 60)  # Convert to minutes
                
                self.logger.info(f"Generated {content.content_type.value} for {request.platform.value}: {content.title[:50]}...")
                
            except Exception as e:
                self.logger.error(f"Error generating content for {request.trend}: {e}")
        
        return generated_content
    
    async def _publish_content(self, generated_content: List[Any]) -> List[Any]:
        """Publish generated content to platforms"""
        published_content = []
        
        for content in generated_content:
            try:
                # Check approval status
                if content.approval_status != "approved" and content.approval_status != "auto_approved":
                    self.logger.info(f"Content {content.id} awaiting approval")
                    continue
                
                # Schedule for immediate publishing for urgent content
                publish_time = datetime.now() if content.metadata.get("urgency") == "immediate" else datetime.now() + timedelta(minutes=15)
                
                # Publish to platform
                success = await self._publish_to_platform(content, publish_time)
                
                if success:
                    published_content.append(content)
                    
                    # Update trend response
                    for trend_response in self.trend_responses.values():
                        if trend_response.trend_keyword in content.title:
                            trend_response.published_at = publish_time
                            break
                    
                    self.logger.info(f"Published content {content.id} to {content.platform.value}")
                
            except Exception as e:
                self.logger.error(f"Error publishing content {content.id}: {e}")
        
        return published_content
    
    async def _publish_to_platform(self, content, publish_time: datetime) -> bool:
        """Publish content to specific platform"""
        # Simulated publishing - would integrate with platform APIs
        self.logger.info(f"Publishing to {content.platform.value} at {publish_time}")
        
        # Platform-specific publishing logic would go here
        # TikTok API, Twitter API, LinkedIn API, etc.
        
        return True
    
    async def _execute_amplification(self, published_content: List[Any]):
        """Execute amplification strategies for published content"""
        for content in published_content:
            try:
                # Create initial metrics object
                initial_metrics = ContentMetrics(
                    content_id=content.id,
                    platform=content.platform.value,
                    views=0,
                    likes=0,
                    shares=0,
                    comments=0,
                    engagement_rate=0.0,
                    reach=0,
                    impressions=0,
                    click_through_rate=0.0,
                    conversion_rate=0.0,
                    virality_score=0.0,
                    timestamp=datetime.now()
                )
                
                # Initial analysis
                status = await self.amplification_pipeline.analyze_content_performance(content.id, initial_metrics)
                
                self.logger.info(f"Initial amplification for {content.id}: {status.value}")
                
            except Exception as e:
                self.logger.error(f"Error in amplification for {content.id}: {e}")
        
        # Execute queued amplification actions
        await self.amplification_pipeline.execute_amplification_actions()
    
    async def _monitor_performance(self):
        """Monitor performance of all active content"""
        try:
            # Get performance dashboard
            dashboard = self.amplification_pipeline.get_performance_dashboard()
            
            # Log key metrics
            self.logger.info(f"Performance Summary:")
            self.logger.info(f"  Total Content: {dashboard['summary']['total_content']}")
            self.logger.info(f"  Viral Content: {dashboard['summary']['viral_content']}")
            self.logger.info(f"  Trending Content: {dashboard['summary']['trending_content']}")
            
            # Calculate average response time
            if self.response_times:
                avg_response_time = sum(self.response_times[-10:]) / len(self.response_times[-10:])  # Last 10 responses
                self.logger.info(f"Average Response Time: {avg_response_time:.1f} minutes")
            
            # Store performance metrics
            self.performance_metrics[datetime.now()] = dashboard
            
        except Exception as e:
            self.logger.error(f"Error monitoring performance: {e}")
    
    async def _load_performance_data(self):
        """Load existing performance data"""
        # Would load from database or file
        pass
    
    def get_orchestrator_status(self) -> Dict:
        """Get current orchestrator status"""
        return {
            "state": self.state.value,
            "active_trends": len(self.active_trends),
            "trend_responses": len(self.trend_responses),
            "last_cycle_time": self.last_cycle_time,
            "average_response_time": sum(self.response_times[-10:]) / len(self.response_times[-10:]) if self.response_times else 0,
            "performance_summary": self.amplification_pipeline.get_performance_dashboard()["summary"] if self.amplification_pipeline else {}
        }
    
    async def emergency_response(self, trend_keyword: str, platform: str):
        """Emergency response for viral opportunities"""
        self.logger.info(f"EMERGENCY RESPONSE ACTIVATED: {trend_keyword} on {platform}")
        
        # Create immediate content request
        request = ContentRequest(
            trend=trend_keyword,
            platform=Platform(platform),
            content_type=ContentType.SHORT_VIDEO if platform == "tiktok" else ContentType.QUICK_TIP,
            angle="viral_opportunity",
            urgency="immediate",
            brand_fit_score=1.0,
            keywords=[trend_keyword],
            target_audience=self._get_target_audience(Platform(platform)),
            call_to_action=self._get_cta_for_platform(Platform(platform))
        )
        
        # Generate and publish immediately
        content = await self.content_generator.generate_content(request)
        await self._publish_content([content])
        await self._execute_amplification([content])
        
        self.logger.info(f"Emergency response completed for {trend_keyword}")

# Usage example
async def main():
    orchestrator = SocialSignalLoopOrchestrator()
    
    try:
        # Initialize and start
        await orchestrator.initialize()
        
        # Start the main loop
        await orchestrator.start_social_signal_loop()
        
    except KeyboardInterrupt:
        orchestrator.logger.info("Shutting down Social Signal Loop Orchestrator...")
    except Exception as e:
        orchestrator.logger.error(f"Fatal error: {e}")

if __name__ == "__main__":
    asyncio.run(main())